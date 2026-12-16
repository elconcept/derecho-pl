#!/usr/bin/env python3
"""Rebuild hidden OCR from a reviewed physical-line / semantic-group layout.

This is a PDF writer and validator, not an OCR recognizer. Never edits the source.
Requires PyMuPDF, pypdf, pdfminer.six, pypdfium2, Pillow; Poppler is recommended.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from pypdf import PdfReader
from pypdf.generic import ContentStream, DecodedStreamObject, NameObject
from pdfminer.high_level import extract_text
import pypdfium2 as pdfium

ROLES = {'P', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'Figure'}
TAGS = {'pieczątka', 'grafika', 'podpis', 'parafa', 'odreczny', 'skreślono'}
FIELD_STATUSES = {'filled', 'empty', 'unreadable', 'inactive'}
FIELD_ROLES = {'value', 'label'}
LABEL_POSITIONS = {'before', 'after', 'inline', 'none'}
OCR_TAG = re.compile(r'\[(?:pieczątka|grafika|podpis|parafa|odreczny|odręczny|skreślono|nieczyteln(?:e|y|a|ie))\]', re.IGNORECASE)
EMPTY_MARK = re.compile(r'(?<!\.)\.\.(?!\.)')
UNKNOWN_MARK = re.compile(r'(?<!\?)\?\?(?!\?)')
TEXT_OPS = {b'Tc', b'Tw', b'Tz', b'TL', b'Tf', b'Tr', b'Ts', b'Td', b'TD', b'Tm', b'T*', b'Tj', b'TJ', b"'", b'"'}
# These nonpainting graphics-state operations may appear in OCR text
# objects. They can affect artwork painted *after* ET: preserve stream order.
GRAPHIC_STATE_OPS = {b'g': 1, b'G': 1, b'rg': 3, b'RG': 3, b'k': 4, b'K': 4,
                     b'cm': 6, b'w': 1, b'M': 1}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def read_plan(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def u(text):
    return '<FEFF' + text.encode('utf-16-be').hex().upper() + '>'


def ref(x):
    return f'{x} 0 R'


def refs(xs):
    return '[ ' + ' '.join(map(ref, xs)) + ' ]'


def fmt(a):
    return ' '.join(f'{v:.7f}' for v in a)


def bbox_attr(r):
    return '/A << /O /Layout /BBox [' + fmt(r) + '] >>'


def displayed_to_pdf(page, x, y):
    return fitz.Point(x, y) * page.derotation_matrix * ~page.transformation_matrix


def pdf_box(page, rect):
    r = fitz.Rect(rect)
    pts = [displayed_to_pdf(page, x, y) for x in (r.x0, r.x1) for y in (r.y0, r.y1)]
    return fitz.Rect(min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))


def clean_text(s):
    return isinstance(s, str) and bool(s) and s == unicodedata.normalize('NFC', s) and s == s.strip() and not re.search(r'[^\S ]| {2,}', s)


def check_box(box, page_rect, name):
    require(isinstance(box, list) and len(box) == 4, f'{name}: bbox must have four numbers')
    r = fitz.Rect(box)
    require(r.is_valid and not r.is_empty and all(abs(v) < 1e7 for v in r), f'{name}: invalid bbox')
    require((page_rect + (-0.5,-0.5,0.5,0.5)).contains(r), f'{name}: outside page')
    return r


def validate_figure(fig, page_rect, name, groupbox=None):
    require(fig.get('role') == 'Figure', f'{name}: nested element must be Figure')
    box = check_box(fig['bbox'], page_rect, name)
    if groupbox is not None:
        require((groupbox+(-0.5,-0.5,0.5,0.5)).contains(box), f'{name}: Figure outside group')
    require(isinstance(fig.get('alt'), str) and bool(fig['alt'].strip()), f'{name}: Figure needs Alt')
    require(fig.get('md_tag') in TAGS, f'{name}: Figure needs a supported MD tag')
    if fig['md_tag'] == 'skreślono':
        require(fig['alt'].startswith('[skreślono] ') and bool(fig['alt'][len('[skreślono] '):].strip()), f'{name}: strikeout needs Alt [skreślono] <text>')
        require(not fig.get('lines') and not fig.get('line_indices'), f'{name}: struck text must not be in OCR or ActualText')
        require(fig.get('md_include', True) is True, f'{name}: struck text must be retained in Markdown')
        require('markdown' not in fig, f'{name}: strikeout Markdown must derive from Alt')
    return box


def validate_fields(group):
    """Field metadata is an explicit reviewed semantic inventory, not inferred from dots.

    Offsets are Python Unicode code point offsets in a physical line (end exclusive).
    Label and value ranges can coexist on the same row, even for different fields.
    """
    gid=group['id'];rows=group['lines'];fields=group.get('fields')
    require(isinstance(fields,list),f'{gid}: v2 needs a fields list (empty if no fields)')
    by_id={};members={}
    for f in fields:
        fid=f.get('field_id');status=f.get('field_status');pos=f.get('label_position')
        require(isinstance(fid,str) and bool(fid) and fid not in by_id,f'{gid}: duplicate/invalid field_id')
        require(status in FIELD_STATUSES,f'{gid}/{fid}: invalid field_status')
        require(pos in LABEL_POSITIONS,f'{gid}/{fid}: invalid label_position')
        by_id[fid]=f;members[fid]={'value':[],'label':[]}
    for i,line in enumerate(rows):
        text=line['text'];name=f'{gid}/{i+1}'
        require(not OCR_TAG.search(text), f'{name}: descriptive tag in OCR')
        require('|' not in text or line.get('literal_pipe') is True, f'{name}: artificial pipe separator in OCR')
        spans=line.get('field_refs',[]);require(isinstance(spans,list),f'{name}: invalid field_refs')
        used=[];covered=[]
        for span in spans:
            fid=span.get('field_id');role=span.get('field_role');a=span.get('start');b=span.get('end')
            require(fid in by_id and role in FIELD_ROLES,f'{name}: unknown field or field_role; value/label must be in same group')
            require(type(a) is int and type(b) is int and 0<=a<b<=len(text) and bool(text[a:b].strip()),f'{name}: invalid field range')
            require(not any(a<z and x<b for x,z in used),f'{name}: overlapping field ranges')
            used.append((a,b));members[fid][role].append((i,a,b,text[a:b]))
            if role=='value':covered.append((a,b))
        for m in EMPTY_MARK.finditer(text):
            require(sum(a<=m.start() and m.end()<=b for a,b in covered)==1,f'{name}: .. must belong to exactly one registered empty field')
    for fid,f in by_id.items():
        val=members[fid]['value'];lab=members[fid]['label'];status=f['field_status'];pos=f['label_position'];name=f'{gid}/{fid}'
        v=' '.join(x[3].strip() for x in val)
        n_empty=len(list(EMPTY_MARK.finditer(v)))
        n_unknown=len(list(UNKNOWN_MARK.finditer(v)))
        if status=='empty':
            require(v=='..' and n_empty==1,f'{name}: empty field must contain exactly one .. and no other value')
        elif status=='inactive':
            require(not val,f'{name}: inactive field must have no OCR value or placeholder')
        elif status=='unreadable':
            require(not n_empty and n_unknown>=1 and all(t=='??' for t in v.split()),f'{name}: unreadable field needs ?? per distinguishable unit, not ..')
        else:
            require(bool(v) and not n_empty and any(t!='??' for t in v.split()),f'{name}: filled field needs an actual value and no ..')
        if status!='inactive':
            if pos=='none': require(not lab,f'{name}: label_position none conflicts with label ranges')
            else: require(bool(lab),f'{name}: value and label must be in same semantic group')
            if pos=='before': require(max((i,b) for i,a,b,_ in lab)<=min((i,a) for i,a,b,_ in val),f'{name}: label must precede value')
            if pos=='after': require(max((i,b) for i,a,b,_ in val)<=min((i,a) for i,a,b,_ in lab),f'{name}: value must precede label')
            if pos=='inline': require(set(i for i,_,_,_ in val)==set(i for i,_,_,_ in lab),f'{name}: inline label must share value row(s)')
    return set(by_id)


def validate_plan(doc, source, plan, legacy_v1=False):
    schema=plan.get('schema')
    require(schema=='ocr-layout-v2' or (legacy_v1 and schema=='ocr-layout-v1'), 'Use ocr-layout-v2; v1 only for explicitly approved legacy replay')
    strict=schema=='ocr-layout-v2'
    require(plan.get('source_sha256') == sha(source), 'Layout does not match the source PDF hash')
    require(plan.get('approved') is True, 'Semantic groups/order must be explicitly approved')
    require(len(plan.get('pages', [])) == len(doc), 'Layout must cover every page')
    ids=set();field_ids=set()
    def unique(gid):
        require(isinstance(gid,str) and bool(gid) and gid not in ids, 'Group/Figure IDs must be unique strings');ids.add(gid)
    for i,(page,pp) in enumerate(zip(doc,plan['pages']),1):
        require(pp['page']==i,f'Page {i}: wrong page order')
        require(abs(pp['width']-page.rect.width)<0.1 and abs(pp['height']-page.rect.height)<0.1,f'Page {i}: dimensions do not match')
        require(isinstance(pp['groups'],list),f'Page {i}: groups must be list')
        page_strikes=[];page_rows=[]
        for g in pp['groups']:
            gid=g['id'];unique(gid);role=g['role'];require(role in ROLES,f'{gid}: unsupported role')
            groupbox=check_box(g['bbox'],page.rect,gid)
            if role=='Figure':
                validate_figure(g,page.rect,gid)
                if g['md_tag']=='skreślono': page_strikes.append(g)
            else:
                require(not g.get('alt') and not g.get('md_tag'),f'{gid}: graphic Alt/tag requires Figure role')
            require(isinstance(g['lines'],list) and (g['lines'] or role=='Figure'),f'{gid}: missing lines')
            prev=-1
            for j,line in enumerate(g['lines']):
                name=f'{gid}/{j+1}';text=line['text']
                require(clean_text(text),f'{name}: text must be NFC, nonempty, without redundant whitespace')
                r=check_box(line['bbox'],page.rect,name);page_rows.append(line)
                require((groupbox+(-0.5,-0.5,0.5,0.5)).contains(r),f'{name}: row outside group')
                require(r.y0>=prev-1,f'{name}: rows must follow physical top-to-bottom order within a group');prev=r.y0
                if 'segments' in line:
                    parts=line['segments'];require(parts and ''.join(p['text'] for p in parts)==text,f'{name}: segment text mismatch')
                    last=r.x0
                    for p in parts:
                        x0,x1=p['x'];require(x0>=last-0.1 and x1>x0 and x1<=r.x1+0.1,f'{name}: invalid segment x coordinates');last=x1
                if 'font_size' in line:require(0.5<=float(line['font_size'])<=250,f'{name}: invalid font size')
                if 'baseline_y' in line:require(r.y0-2<=line['baseline_y']<=r.y1+2,f'{name}: baseline outside row')
            if 'md_include' in g:require(isinstance(g['md_include'],bool),f'{gid}: md_include must be boolean')
            if 'markdown' in g:require(isinstance(g['markdown'],str),f'{gid}: markdown must be string')
            if not strict:
                require(not g.get('figures') and not g.get('fields'), f'{gid}: v1 replay cannot contain v2 metadata')
                continue
            new_fields=validate_fields(g);require(not field_ids.intersection(new_fields),f'{gid}: field_id split/reused across groups');field_ids.update(new_fields)
            figures=g.get('figures',[]);require(isinstance(figures,list),f'{gid}: invalid figures')
            require(not figures or role!='Figure',f'{gid}: nested Figures require a text group')
            require(not figures or ('markdown' not in g and g.get('md_include',True)),f'{gid}: a group with nested Figures must preserve their Markdown')
            occupied=set()
            for f in figures:
                fid=f['id'];unique(fid);fb=validate_figure(f,page.rect,fid,groupbox)
                require('lines' not in f,f'{fid}: nested Figure uses line_indices, not duplicated lines')
                require(not f.get('figures'),f'{fid}: recursive nested Figures not supported')
                indices=f.get('line_indices',[]);after=f.get('after_line')
                require(isinstance(indices,list) and all(type(n) is int for n in indices),f'{fid}: invalid line_indices')
                require(type(after) is int and 0<=after<=len(g['lines']),f'{fid}: after_line outside group')
                if indices:
                    require(indices==list(range(after,after+len(indices))) and indices[-1]<len(g['lines']),f'{fid}: associated rows must be contiguous and follow after_line')
                    require(not occupied.intersection(indices),f'{fid}: two Figures own the same row');occupied.update(indices)
                    for n in indices:require((fb+(-0.5,-0.5,0.5,0.5)).contains(fitz.Rect(g['lines'][n]['bbox'])),f'{fid}: associated line outside Figure BBox')
                if f['md_tag']=='skreślono':page_strikes.append(f)
            for f in figures:
                if not f.get('line_indices'):
                    after=f['after_line']
                    require(not (after in occupied and after-1 in occupied),f'{f["id"]}: graphic anchor interrupts another Figure')
        if strict:
            for f in page_strikes:
                struck=f['alt'][len('[skreślono] '):].strip();fb=fitz.Rect(f['bbox'])
                for row in page_rows:
                    if fb.intersects(fitz.Rect(row['bbox'])):
                        require(struck.casefold() not in row['text'].casefold(),f'{f["id"]}: struck text duplicated in overlapping OCR row')


def parse_stream(data):
    s=DecodedStreamObject();s.set_data(data)
    return ContentStream(s,None)


def source_preflight(doc):
    require(doc.is_pdf and not doc.needs_pass,'Unencrypted PDF required')
    require(not doc.is_encrypted,'Encrypted PDF is not supported')
    # Reject interactive/signed PDFs rather than silently invalidate evidence or semantics.
    require(doc.xref_get_key(doc.pdf_catalog(),'AcroForm')[0]=='null','AcroForm/signature present: no automatic rewrite')
    require(doc.xref_get_key(doc.pdf_catalog(),'Perms')[0]=='null','PDF permissions/signature present: no automatic rewrite')
    require(doc.xref_get_key(doc.pdf_catalog(),'OCProperties')[0]=='null','Optional-content PDF: no automatic rewrite')
    for page in doc:
        require(page.first_annot is None and page.first_widget is None and not page.get_links(),f'Page {page.number+1}: annotation/widget/link requires separate handling')
        require(all(span['type']==3 for span in page.get_texttrace()),f'Page {page.number+1}: visible or nonstandard text found; refusing to remove it')
        for x,*_ in page.get_xobjects():
            cs=parse_stream(doc.xref_stream(x))
            require(not any(op in {b'BT', b'BDC',b'BMC',b'EMC'} for _,op in cs.operations),f'Page {page.number+1}: text or marked content inside Form XObject requires separate handling')


def finite_number(n):
    return isinstance(n,(int,float)) and not isinstance(n,bool) and math.isfinite(n)


def strip_ocr(doc,page):
    """Remove only nonpainting OCR and old page-level semantic tags, preserving other operations.
    The preflight and exact before/after raster comparison are mandatory.
    """
    cs=parse_stream(b'\n'.join(doc.xref_stream(x) for x in page.get_contents()))
    out=[]; inside=False; tr=0; qstack=[]; marks=0
    for operands,op in cs.operations:
        if op in {b'BMC',b'BDC'}:
            require(not operands or str(operands[0])!='/OC','Optional content not supported')
            # External resource property names can encode more than structure.
            if op==b'BDC': require(len(operands)==2 and isinstance(operands[1],dict),'Non-inline marked-content properties not supported')
            marks+=1; continue
        if op==b'EMC':
            marks-=1;require(marks>=0,'Unbalanced marked content');continue
        if op in {b'MP',b'DP'}:
            continue
        if op==b'BT':
            require(not inside,'Nested text objects');inside=True;continue
        if op==b'ET':
            require(inside,'Unbalanced text object');inside=False;continue
        where=f'Page {page.number+1}, operator {op.decode("ascii","backslashreplace")}'
        if op==b'Tr':
            # Rendering mode is text graphics state (including before BT and
            # after ET), saved and restored by q/Q. It does not paint itself.
            require(len(operands)==1 and isinstance(operands[0],int)
                    and not isinstance(operands[0],bool) and 0<=operands[0]<=7,
                    f'{where}: invalid text rendering mode; refusing rewrite')
            tr=int(operands[0])
            continue
        if op==b'Tf':
            # A font selection does not paint or affect the image layer.
            require(len(operands)==2 and isinstance(operands[0],NameObject)
                    and finite_number(operands[1]),f'{where}: invalid font selection')
            continue
        if inside:
            if op in GRAPHIC_STATE_OPS:
                require(len(operands)==GRAPHIC_STATE_OPS[op] and all(map(finite_number,operands)),
                    f'{where}: invalid graphics-state operands')
                if op in {b'w',b'M'}:
                    require(operands[0]>=(1 if op==b'M' else 0),f'{where}: invalid line parameter')
                out.append((operands,op))
                continue
            require(op in TEXT_OPS,f'{where}: unsupported operation inside BT/ET; refusing rewrite')
            if op in {b'Tj',b'TJ',b"'",b'"'}: require(tr==3,f'{where}: only invisible mode 3 text can be removed')
            continue
        if op==b'q': qstack.append(tr)
        elif op==b'Q': require(qstack,'Unbalanced graphics state');tr=qstack.pop()
        require(op not in TEXT_OPS,f'{where}: unexpected text operator outside BT/ET; refusing rewrite')
        out.append((operands,op))
    require(not inside and not qstack and marks==0,'Unbalanced content stream')
    cs.operations=out
    return cs.get_data()


def find_font(explicit):
    if explicit: return str(Path(explicit))
    for p in ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if Path(p).is_file(): return p
    if shutil.which('fc-match'):
        p=subprocess.check_output(['fc-match','-f','%{file}','Liberation Sans'],text=True).strip()
        if Path(p).is_file(): return p
    raise ValueError('Provide an installed Unicode TrueType font with --font')


def group_events(g):
    """Yield physical text rows and nested Figures in reviewed reading order."""
    rows=g['lines'];figures=g.get('figures',[]);owners={};anchors={}
    for f in figures:
        indices=f.get('line_indices',[])
        if indices:
            owners[indices[0]]=f
        else:
            anchors.setdefault(f['after_line'],[]).append(f)
    i=0
    while i<=len(rows):
        for f in anchors.get(i,[]):yield ('figure',f,[])
        if i==len(rows):break
        if i in owners:
            f=owners[i];rr=[rows[n] for n in f['line_indices']];yield ('figure',f,rr);i+=len(rr)
        else:
            yield ('line',rows[i],None);i+=1


def build_pdf(source, plan, target, fontpath, legacy_v1=False):
    doc=fitz.open(source)
    validate_plan(doc,source,plan,legacy_v1);source_preflight(doc)
    font=fitz.Font(fontfile=fontpath)
    cat=doc.pdf_catalog();root=doc.get_new_xref();document=doc.get_new_xref();parent=doc.get_new_xref()
    top=[];numbers=[];geom=[]
    for page,pp in zip(doc,plan['pages']):
        graphic=strip_ocr(doc,page)
        fname='OCRRebuild';names={item[4] for item in page.get_fonts()}
        while fname in names:fname+='X'
        page.insert_font(fontname=fname,fontfile=fontpath)
        chunks=[b'/Artifact BMC\nq\n',graphic,b'\nQ\nEMC\nq\n'];mcids=[];page_geometry=[]
        def write_row(line, cx, tag, name):
            r=fitz.Rect(line['bbox']);t=line['text']
            fs=float(line.get('font_size',r.height/(font.ascender-font.descender)))
            base=float(line.get('baseline_y',r.y0+font.ascender*fs))
            parts=line.get('segments',[{'text':t,'x':[r.x0,r.x1]}]);n=len(mcids);mcids.append(cx)
            textops=[f'/{tag} << /MCID {n} /ActualText {u(t)} >> BDC\nBT /{fname} {fs:.7f} Tf 3 Tr\n']
            for part in parts:
                pt=part['text'];x0,x1=part['x'];length=font.text_length(pt,fontsize=fs)
                require(length>0,'Zero-width text segment')
                glyphs=[font.has_glyph(ord(c)) for c in pt];require(all(glyphs),f'Font lacks glyph(s) in {name}; use another font')
                scale=(x1-x0)/length
                o=displayed_to_pdf(page,x0,base);vx=displayed_to_pdf(page,x0+1,base)-o;vy=displayed_to_pdf(page,x0,base-1)-o
                matrix=[scale*vx.x,scale*vx.y,vy.x,vy.y,o.x,o.y]
                textops.append(fmt(matrix)+' Tm <'+''.join(f'{v:04X}' for v in glyphs)+'> Tj\n')
            textops.append('ET\nEMC\n');chunks.append(''.join(textops).encode('ascii'))
            actual=fitz.Rect(parts[0]['x'][0],base-font.ascender*fs,parts[-1]['x'][1],base-font.descender*fs)
            require((page.rect+(-0.5,-0.5,0.5,0.5)).contains(actual),f'{name}: font bbox outside page')
            tol=max(2.0,0.12*r.height)
            require(max(abs(a-b) for a,b in zip(actual,r))<=tol,f'{name}: reconstructed text exceeds approved row geometry')
            return n,{'text':t,'bbox':list(actual)}
        def anchor(gx,box):
            n=len(mcids);mcids.append(gx);r=pdf_box(page,box)
            chunks.append(f'/Figure << /MCID {n} >> BDC\nq {fmt([r.x0,r.y0,r.width,r.height])} re n Q\nEMC\n'.encode('ascii'))
            return n
        def write_element(g, rows, parent_x, gx, nested=False):
            role=g['role'];box=fitz.Rect(g['bbox']);actual_rows=[];actual_figures=[];kids=[]
            events=list(group_events(g)) if not nested else [('line',l,None) for l in rows]
            use_children=len(events)>1 or bool(g.get('figures'))
            n=None
            for kind,item,owned in events:
                if kind=='figure':
                    fx=doc.get_new_xref();kids.append(fx)
                    info=write_element(item,owned,gx,fx,True);actual_figures.append(info);actual_rows.extend(info['lines']);box|=fitz.Rect(info['bbox'])
                else:
                    cx=doc.get_new_xref() if use_children else gx
                    n,ar=write_row(item,cx,'Span' if use_children else role,g['id'])
                    box|=fitz.Rect(ar['bbox']);actual_rows.append(ar)
                    if use_children:
                        kids.append(cx)
                        doc.update_object(cx,f'<< /Type /StructElem /S /Span /P {ref(gx)} /Pg {ref(page.xref)} /K {n} /ActualText {u(item["text"])} >>')
            if not events:n=anchor(gx,box)
            k=refs(kids) if use_children else str(n)
            alt=' /Alt '+u(g['alt']) if role=='Figure' else ''
            # A parent's ActualText would replace the nested graphic descriptions in
            # a structure-aware consumer. With Figures, text belongs to its children.
            actual=' /ActualText '+u('\n'.join(x['text'] for x in rows)) if rows and not g.get('figures') else ''
            doc.update_object(gx,f'<< /Type /StructElem /S /{role} /P {ref(parent_x)} /Pg {ref(page.xref)} /K {k} {bbox_attr(pdf_box(page,box))}{alt}{actual} >>')
            return {'id':g['id'],'bbox':list(box),'lines':actual_rows,'figures':actual_figures}
        for g in pp['groups']:
            gx=doc.get_new_xref();top.append(gx)
            page_geometry.append(write_element(g,g['lines'],document,gx))
        chunks.append(b'Q\n');stream=doc.get_new_xref();doc.update_object(stream,'<< >>');doc.update_stream(stream,b''.join(chunks));page.set_contents(stream)
        key=page.number;doc.xref_set_key(page.xref,'StructParents',str(key));numbers.append(f'{key} {refs(mcids)}')
        geom.append({'page':key+1,'groups':page_geometry})
    doc.update_object(document,f'<< /Type /StructElem /S /Document /P {ref(root)} /K {refs(top)} >>')
    doc.update_object(parent,'<< /Nums [ '+' '.join(numbers)+' ] >>')
    doc.update_object(root,f'<< /Type /StructTreeRoot /K [{ref(document)}] /ParentTree {ref(parent)} /ParentTreeNextKey {len(doc)} >>')
    doc.xref_set_key(cat,'StructTreeRoot',ref(root));doc.xref_set_key(cat,'MarkInfo','<< /Marked true >>');doc.xref_set_key(cat,'Version','/1.7')
    if plan.get('language'):doc.xref_set_key(cat,'Lang',u(plan['language']))
    doc.subset_fonts();doc.save(target,garbage=4,deflate=True);doc.close()
    return geom


def extract_expected(pp):
    groups=['\n'.join(r['text'] for r in g['lines']) for g in pp['groups'] if g['lines']]
    return '\n\n'.join(groups)


def tokens(s):
    return s.split()


def compare_lines(s):
    # Only skip empty separators and trailing transport whitespace. Do not repair content.
    return [l for l in s.replace('\r\n','\n').replace('\r','\n').splitlines() if l.strip()]


def pdfminer_group_mismatch(expected, actual):
    # Diagnostic only. Do not repair or reclassify the failed extraction as PASS.
    exp=expected.splitlines()
    got=actual.splitlines()
    first=next((i for i,(a,b) in enumerate(zip(exp,got),1) if a!=b),min(len(exp),len(got))+1)
    if compare_lines(expected)==compare_lines(actual):
        kind='group_separators'
    elif tokens(expected)==tokens(actual):
        kind='line_breaks_or_whitespace'
    elif sorted(tokens(expected))==sorted(tokens(actual)):
        kind='reading_order'
    else:
        kind='text_or_tokenization'
    return {'mismatch':kind,'first_differing_line':first,'expected_lines':len(exp),'actual_lines':len(got)}


def pix_equal(a,b):
    return (a.width,a.height,a.n,a.samples)==(b.width,b.height,b.n,b.samples)


def native_group_text(el):
    """Extract logical text from the actual PDF tree, not the layout plan.

    Figure Alt is intentionally excluded from searchable transcription.
    """
    if '/ActualText' in el:return str(el['/ActualText'])
    k=el.get('/K')
    if isinstance(k,list):return '\n'.join(t for child in k if (t:=native_group_text(child.get_object())))
    return ''


def validate_native(target,plan):
    reader=PdfReader(target);r=reader.trailer['/Root']['/StructTreeRoot'];d=r['/K'][0].get_object();top=d['/K'];expected=[g for pp in plan['pages'] for g in pp['groups']]
    require(len(top)==len(expected),'Native group count mismatch')
    nums=r['/ParentTree']['/Nums'];require(len(nums)==2*len(plan['pages']),'ParentTree page count mismatch')
    off=0;native_pages=[]
    for i,pp in enumerate(plan['pages']):
        require(nums[2*i]==i and reader.pages[i]['/StructParents']==i,'ParentTree page key mismatch')
        arr=nums[2*i+1];mid=0;native=[]
        def check_mcid(el):
            nonlocal mid
            require(el['/K']==mid and arr[mid].indirect_reference==el.indirect_reference,'MCID/ParentTree mismatch');mid+=1
        def check_element(el,g,rows,parent_el,nested=False):
            require(el['/S']=='/'+g['role'] and '/BBox' in el['/A'],'Native role/BBox mismatch')
            require(el['/P'].indirect_reference==parent_el.indirect_reference,'Structure parent mismatch')
            require(el['/Pg'].indirect_reference==reader.pages[i].indirect_reference,'Structure page mismatch')
            if g['role']=='Figure':
                require(el['/Alt']==g['alt'],'Alt mismatch')
                if not rows:require('/ActualText' not in el,'Nontext/strikeout Figure has ActualText')
            events=list(group_events(g)) if not nested else [('line',l,None) for l in rows]
            use_children=len(events)>1 or bool(g.get('figures'))
            expected_text='\n'.join(l['text'] for l in rows)
            if g.get('figures'):require('/ActualText' not in el,'Parent ActualText masks Figure descriptions')
            elif rows:require(el['/ActualText']==expected_text,'Native ActualText mismatch')
            require(native_group_text(el)==expected_text,'Native group transcription mismatch')
            if use_children:
                require(len(el['/K'])==len(events),'Native child count mismatch')
                for event,kid in zip(events,el['/K']):
                    kind,item,owned=event;child=kid.get_object()
                    if kind=='figure':check_element(child,item,owned,el,True)
                    else:
                        require(child['/S']=='/Span' and child['/ActualText']==item['text'],'Native physical row mismatch')
                        require(child['/P'].indirect_reference==el.indirect_reference,'Span parent mismatch')
                        check_mcid(child)
            else:check_mcid(el)
        for g in pp['groups']:
            el=top[off].get_object();off+=1;check_element(el,g,g['lines'],d)
            t=native_group_text(el)
            if t:native.append(t)
        require(mid==len(arr),'ParentTree has extra entries')
        native_pages.append('\n\n'.join(native))
    return native_pages


def image_fingerprints(doc,page):
    # Compare decoded image and soft-mask streams, independent of object numbering
    # or harmless stream recompression. Inline images are covered by render checks.
    objects=set()
    for item in page.get_images(full=True):
        for x in item[:2]:
            if x:objects.add(x)
    return sorted(set(hashlib.sha256(doc.xref_stream(x)).hexdigest() for x in objects))


def validate(source,target,plan,work):
    expected=[];checks=[];a=fitz.open(source);b=fitz.open(target);pa=pdfium.PdfDocument(source);pb=pdfium.PdfDocument(target)
    require(len(a)==len(b),'Page count changed')
    def add(name,ok,**kw): checks.append({'check':name,'pass':bool(ok),**kw})
    raw_dir=Path(work)/'extraction';raw_dir.mkdir(exist_ok=True,parents=True)
    native_pages=None
    try:
        native_pages=validate_native(target,plan);add('native_structure',True)
    except Exception as e:add('native_structure',False,error=str(e))
    for i,pp in enumerate(plan['pages']):
        exp=extract_expected(pp);expected.append(exp);idx=i+1
        mineral_raw=extract_text(str(target),page_numbers=[i]);mineral=mineral_raw.replace('\r\n','\n').rstrip('\n\r\f')
        mup=b[i].get_text('text',sort=False);tp=pb[i].get_textpage();ium=tp.get_text_range();tp.close()
        for name,val in [('pdfminer',mineral_raw),('pymupdf',mup),('pdfium',ium)]:
            (raw_dir/f'p{idx:04d}-{name}.txt').write_text(val,encoding='utf-8')
        if native_pages is not None:
            (raw_dir/f'p{idx:04d}-native.txt').write_text(native_pages[i]+'\n',encoding='utf-8')
            add('native_exact_groups',native_pages[i]==exp,page=idx)
        add('pdfminer_exact_groups',mineral==exp,page=idx,
            **(pdfminer_group_mismatch(exp,mineral) if mineral!=exp else {}))
        add('pymupdf_physical_lines',compare_lines(mup)==compare_lines(exp),page=idx)
        add('pdfium_token_order',tokens(ium)==tokens(exp),page=idx)
        add('all_text_invisible',all(s['type']==3 for s in b[i].get_texttrace()),page=idx)
        add('image_streams_unchanged',image_fingerprints(a,a[i])==image_fingerprints(b,b[i]),page=idx)
        if shutil.which('pdftotext'):
            cp=subprocess.run(['pdftotext','-f',str(idx),'-l',str(idx),'-raw','-enc','UTF-8',str(target),'-'],capture_output=True,check=True)
            pop=cp.stdout.decode('utf-8');(raw_dir/f'p{idx:04d}-poppler-raw.txt').write_text(pop,encoding='utf-8')
            add('poppler_raw_token_order',tokens(pop)==tokens(exp),page=idx)
        for dpi in (144,200):
            add('render_mupdf_exact',pix_equal(a[i].get_pixmap(dpi=dpi,alpha=False),b[i].get_pixmap(dpi=dpi,alpha=False)),page=idx,dpi=dpi)
        ia=pa[i].render(scale=200/72).to_pil();ib=pb[i].render(scale=200/72).to_pil()
        add('render_pdfium_exact',ia.size==ib.size and ia.mode==ib.mode and ia.tobytes()==ib.tobytes(),page=idx,dpi=200)
    if shutil.which('pdfinfo'):
        cp=subprocess.run(['pdfinfo','-struct-text',str(target)],capture_output=True)
        (Path(work)/'native-structure.txt').write_bytes(cp.stdout)
        add('poppler_structure_no_warnings',cp.returncode==0 and not cp.stderr.strip(),stderr=cp.stderr.decode('utf-8','replace'))
    (Path(work)/'expected.txt').write_text('\n\f\n'.join(expected)+'\n',encoding='utf-8')
    add('source_unchanged',sha(source)==plan['source_sha256'])
    report={'pass':all(c['pass'] for c in checks),'source_sha256':sha(source),'output_sha256':sha(target),'schema':plan['schema'],'pages':len(b),'nested_figures':sum(len(g.get('figures',[])) for p in plan['pages'] for g in p['groups']),'fields':sum(len(g.get('fields',[])) for p in plan['pages'] for g in p['groups']),'groups':sum(len(p['groups']) for p in plan['pages']),'rows':sum(len(g['lines']) for p in plan['pages'] for g in p['groups']),'poppler_available':bool(shutil.which('pdftotext')),'checks':checks}
    dump(Path(work)/'validation.json',report);a.close();b.close();pa.close();pb.close()
    return report


def figure_md(g,rows):
    tag='['+g['md_tag']+']'
    body='\n'.join(l['text'] for l in rows) or g['alt']
    return body if body.startswith(tag) else tag+' '+body


def markdown(plan,target,path):
    pages=[];total=len(plan['pages'])
    for pp in plan['pages']:
        blocks=[f'==< {Path(target).name} (Page {pp["page"]}/{total}) >==']
        for g in pp['groups']:
            if not g.get('md_include',True):continue
            if g.get('figures'):
                body='\n'.join(figure_md(item,owned) if kind=='figure' else item['text'] for kind,item,owned in group_events(g))
            elif g['role']=='Figure':
                body=figure_md(g,g['lines']) if 'markdown' not in g else '['+g['md_tag']+'] '+g['markdown']
            else:body=g.get('markdown','\n'.join(l['text'] for l in g['lines']))
            if body:blocks.append(body)
        pages.append('\n\n'.join(blocks))
    Path(path).write_text('\n\n'.join(pages)+'\n',encoding='utf-8')


def inspect_pdf(source,work,dpi):
    doc=fitz.open(source);work=Path(work);work.mkdir(exist_ok=True,parents=True);pages=[]
    for p in doc:
        img=work/f'p{p.number+1:04d}.png';p.get_pixmap(dpi=dpi,alpha=False).save(img)
        blocks=[]
        for b in p.get_text('dict',sort=False)['blocks']:
            if b['type']!=0:continue
            rows=[]
            for line in b['lines']:
                rows.append({'bbox':list(fitz.Rect(line['bbox'])*p.rotation_matrix),'text':''.join(s['text'] for s in line['spans']),'spans':[{'text':s['text'],'bbox':list(fitz.Rect(s['bbox'])*p.rotation_matrix),'size':s['size'],'origin':list(fitz.Point(s['origin'])*p.rotation_matrix)} for s in line['spans']]})
            blocks.append({'bbox':list(fitz.Rect(b['bbox'])*p.rotation_matrix),'lines':rows})
        pages.append({'page':p.number+1,'width':p.rect.width,'height':p.rect.height,'rotation':p.rotation,'image':img.name,'text_types':sorted(set(s['type'] for s in p.get_texttrace())),'blocks':blocks})
    dump(work/'inspection.json',{'source_sha256':sha(source),'pages':pages});doc.close()


def overlay(source,plan,work,dpi):
    doc=fitz.open(source);work=Path(work);work.mkdir(exist_ok=True,parents=True)
    for p,pp in zip(doc,plan['pages']):
        pix=p.get_pixmap(dpi=dpi,alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);draw=ImageDraw.Draw(im);sx=im.width/p.rect.width;sy=im.height/p.rect.height
        def box(r):return [r[0]*sx,r[1]*sy,r[2]*sx,r[3]*sy]
        for g in pp['groups']:
            rr=box(g['bbox']);draw.rectangle(rr,outline='#ef8c20',width=3);draw.text((rr[0]+3,max(0,rr[1]-13)),g['id'],fill='#b35000',stroke_width=1,stroke_fill='white')
            for l in g['lines']:draw.rectangle(box(l['bbox']),outline='#1c77d4',width=1)
            for f in g.get('figures',[]):
                rr=box(f['bbox']);draw.rectangle(rr,outline='#9b35a9',width=2);draw.text((rr[0]+3,max(0,rr[1]-13)),f['id'],fill='#7c208b',stroke_width=1,stroke_fill='white')
        im.save(work/f'p{p.number+1:04d}-bbox.png')
    doc.close()


def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='cmd',required=True)
    for name in ('inspect','overlay','build'):
        p=sub.add_parser(name);p.add_argument('source',type=Path);p.add_argument('--work',type=Path,required=True)
        if name!='inspect':p.add_argument('--plan',type=Path,required=True)
        if name!='build':p.add_argument('--dpi',type=int,default=144)
        else:p.add_argument('--output',type=Path,required=True);p.add_argument('--font');p.add_argument('--md',type=Path);p.add_argument('--legacy-v1',action='store_true',help='Only replay an explicitly approved historical v1 plan; never use for new documents')
    args=ap.parse_args();args.work.mkdir(parents=True,exist_ok=True)
    if args.cmd=='inspect':inspect_pdf(args.source,args.work,args.dpi);return 0
    plan=read_plan(args.plan)
    if args.cmd=='overlay':overlay(args.source,plan,args.work,args.dpi);return 0
    require(args.source.resolve()!=args.output.resolve(),'Never overwrite the source PDF')
    require(not args.output.exists(),'Output already exists; choose a fresh path')
    if args.md:require(args.md.resolve() not in {args.source.resolve(),args.output.resolve()} and not args.md.exists(),'Choose a new Markdown path')
    # Failed candidates stay under work; never rename them to the deliverable.
    candidate=args.work/'candidate.pdf';require(candidate.resolve() not in {args.source.resolve(),args.output.resolve()},'Use a separate work directory')
    if candidate.exists():candidate.unlink()
    geom=build_pdf(args.source,plan,candidate,find_font(args.font),args.legacy_v1);dump(args.work/'actual-geometry.json',geom)
    actual_plan={'pages':geom}
    overlay(candidate,actual_plan,args.work/'actual-overlay',144)
    result=validate(args.source,candidate,plan,args.work)
    if not result['pass']:
        print(json.dumps(result,ensure_ascii=False,indent=2));return 2
    args.output.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(candidate,args.output)
    if args.md: markdown(plan,args.output,args.md)
    print(json.dumps(result,ensure_ascii=False,indent=2));return 0


if __name__=='__main__':
    try:sys.exit(main())
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);sys.exit(1)
