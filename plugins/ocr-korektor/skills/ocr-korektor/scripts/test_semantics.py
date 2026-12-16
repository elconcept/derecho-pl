#!/usr/bin/env python3
"""Synthetic regression of v2. No user documents or personal data are required."""
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import fitz
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader
import ocr_pdf as o


class Semantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        cls.source=cls.root/'source.pdf'
        cls.font=o.find_font(None)
        ff=ImageFont.truetype(cls.font,20)
        font=fitz.Font(fontfile=cls.font)
        words=['Jan Nowak','Imię i nazwisko','Data: ..','?? ??','Jednostka','wariant drugi','Jan Nowak','Podpis']
        im=Image.new('RGB',(800,1120),'white');dr=ImageDraw.Draw(im)
        for j,t in enumerate(words):
            dr.text((70,100+j*29),t.replace('..','................') if j==2 else ('nn nn' if j==3 else t),font=ff,fill='black')
        dr.text((290,245),'wariant pierwszy',font=ff,fill='black');dr.line((290,255,447,255),fill='black',width=2)
        buf=io.BytesIO();im.save(buf,format='PNG');d=fitz.open();p=d.new_page(width=400,height=560);p.insert_image(p.rect,stream=buf.getvalue());d.save(cls.source);d.close()
        g={'id':'form','role':'P','bbox':[34,47,250,180],'lines':[{'text':t,'bbox':[35,49+j*14.5,35+font.text_length(t,fontsize=10),62+j*14.5]} for j,t in enumerate(words)],'fields':[]}
        def field(id,status,position,values,labels=()):
            g['fields'].append({'field_id':id,'field_status':status,'label_position':position})
            for role,rs in [('value',values),('label',labels)]:
                for i,t in rs:
                    l=g['lines'][i];a=l['text'].index(t);l.setdefault('field_refs',[]).append({'field_id':id,'field_role':role,'start':a,'end':a+len(t)})
        field('name','filled','after',[(0,words[0])],[(1,words[1])]);field('date','empty','before',[(2,'..')],[(2,'Data:')]);field('unit','unreadable','after',[(3,'?? ??')],[(4,'Jednostka')]);field('inactive','inactive','none',[]);field('sign','filled','after',[(6,words[6])],[(7,words[7])])
        g['figures']=[{'id':'strike','role':'Figure','md_tag':'skreślono','alt':'[skreślono] wariant pierwszy','bbox':[145,120,225,135],'after_line':5,'line_indices':[]},{'id':'signature','role':'Figure','md_tag':'podpis','alt':'[podpis] Jan Nowak','bbox':g['lines'][6]['bbox'],'after_line':6,'line_indices':[6]}]
        cls.plan={'schema':'ocr-layout-v2','source_sha256':o.sha(cls.source),'approved':True,'language':'pl-PL','pages':[{'page':1,'width':400,'height':560,'groups':[g]}]}

    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def check(self,plan):
        with fitz.open(self.source) as doc:o.validate_plan(doc,self.source,plan)

    def reject(self,mutator):
        p=copy.deepcopy(self.plan);g=p['pages'][0]['groups'][0];mutator(p,g)
        with self.assertRaises((ValueError,KeyError,TypeError)):self.check(p)

    def test_valid_plan(self):self.check(self.plan)
    def test_legacy_not_implicit(self):self.reject(lambda p,g:p.update(schema='ocr-layout-v1'))
    def test_unregistered_marker(self):self.reject(lambda p,g:g['lines'][5].update(text='wariant drugi ..'))
    def test_filled_has_marker(self):self.reject(lambda p,g:g['fields'][1].update(field_status='filled'))
    def test_inactive_has_marker(self):self.reject(lambda p,g:g['fields'][1].update(field_status='inactive'))
    def test_unreadable_is_not_empty(self):self.reject(lambda p,g:g['fields'][2].update(field_status='empty'))
    def test_duplicate_empty_marker(self):
        def change(p,g):g['lines'][2].update(text='Data: .. ..');g['lines'][2]['field_refs'][1]['end']=11
        self.reject(change)
    def test_missing_label(self):self.reject(lambda p,g:g['lines'][1].pop('field_refs'))
    def test_split_group(self):
        def change(p,g):
            row=g['lines'][1];p['pages'][0]['groups'].append({'id':'orphan','role':'P','bbox':row['bbox'],'lines':[copy.deepcopy(row)],'fields':[]});g['lines'][1].pop('field_refs')
        self.reject(change)
    def test_wrong_label_order(self):self.reject(lambda p,g:g['fields'][0].update(label_position='before'))
    def test_tag_in_ocr(self):self.reject(lambda p,g:g['lines'][5].update(text='[skreślono] wariant pierwszy'))
    def test_artificial_pipe(self):self.reject(lambda p,g:g['lines'][5].update(text='wariant | drugi'))
    def test_strike_has_text(self):self.reject(lambda p,g:g['figures'][0].update(line_indices=[5]))
    def test_strike_has_wrong_alt(self):self.reject(lambda p,g:g['figures'][0].update(alt='wariant pierwszy'))
    def test_strike_cannot_be_omitted_from_md(self):self.reject(lambda p,g:g['figures'][0].update(md_include=False))
    def test_strike_repeated_in_ocr_region(self):
        def change(p,g):g['lines'][5].update(text='wariant pierwszy',bbox=[145,121.5,225,134.5])
        self.reject(change)
    def test_end_to_end(self):
        r=self.root/'positive';r.mkdir();o.dump(r/'plan.json',self.plan)
        result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',str(self.source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),'--output',str(r/'result.pdf'),'--md',str(r/'result.md')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        report=json.loads((r/'work/validation.json').read_text());self.assertTrue(report['pass']);self.assertEqual(report['nested_figures'],2);self.assertEqual(report['fields'],5)
        expected=o.extract_expected(self.plan['pages'][0]);actual=(r/'work/extraction/p0001-native.txt').read_text().rstrip('\n');self.assertEqual(actual,expected)
        md=(r/'result.md').read_text();self.assertEqual(md.count('[skreślono] wariant pierwszy'),1);self.assertIn('[podpis] Jan Nowak\nPodpis',md)
        self.assertNotIn('wariant pierwszy',fitz.open(r/'result.pdf')[0].get_text())
        rr=PdfReader(r/'result.pdf');grp=rr.trailer['/Root']['/StructTreeRoot']['/K'][0].get_object()['/K'][0].get_object();self.assertNotIn('/ActualText',grp)
        fig=[c.get_object() for c in grp['/K'] if c.get_object()['/S']=='/Figure'];self.assertEqual(len(fig),2);self.assertEqual(fig[0]['/Alt'],'[skreślono] wariant pierwszy');self.assertNotIn('/ActualText',fig[0]);self.assertEqual(fig[1]['/ActualText'],'Jan Nowak')
    def source_with_old_ocr(self,name,ops):
        path=self.root/name
        with fitz.open(self.source) as doc:
            page=doc[0];page.insert_font(fontname='helv')
            x=doc.get_new_xref();doc.update_object(x,'<< >>')
            graphic=b'\n'.join(doc.xref_stream(x) for x in page.get_contents())
            doc.update_stream(x,graphic+b'\n'+ops+b'\n');page.set_contents(x)
            doc.save(path)
        return path

    def test_device_color_in_old_ocr_build(self):
        # The path after ET inherits colour set inside BT. Dropping colours would
        # change visible artwork even though the old text itself is invisible.
        source=self.source_with_old_ocr('color.pdf',
            b'q 0 g 0 G BT /helv 10 Tf 3 Tr 20 20 Td '
            b'0.45 g 0.6 G 0 0 0 0.2 k 0 0 0 0.9 K '
            b'1 0 0 rg 0 0 1 RG (Obsolete) Tj ET 10 10 15 15 re B Q')
        r=self.root/'color';r.mkdir()
        plan=copy.deepcopy(self.plan);plan['source_sha256']=o.sha(source)
        o.dump(r/'plan.json',plan)
        result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',
            str(source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),
            '--output',str(r/'result.pdf')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertTrue(json.loads((r/'work/validation.json').read_text())['pass'])
        with fitz.open(r/'result.pdf') as doc:
            self.assertNotIn('Obsolete',doc[0].get_text())
        self.assertEqual(o.sha(source),plan['source_sha256'])

    def test_other_graphics_inside_text_still_rejected(self):
        source=self.source_with_old_ocr('unsupported.pdf',
            b'BT /helv 10 Tf 3 Tr 20 20 Td 10 10 2 2 re (Old) Tj ET')
        with fitz.open(source) as doc:
            with self.assertRaisesRegex(ValueError,r'Page 1, operator re: unsupported'):
                o.strip_ocr(doc,doc[0])

    def test_color_does_not_allow_visible_text(self):
        source=self.source_with_old_ocr('visible.pdf',
            b'BT /helv 10 Tf 0 Tr 0 g 20 20 Td (Visible) Tj ET')
        with fitz.open(source) as doc:
            with self.assertRaisesRegex(ValueError,'visible or nonstandard'):
                o.source_preflight(doc)
            with self.assertRaisesRegex(ValueError,r'Page 1, operator Tj: only invisible'):
                o.strip_ocr(doc,doc[0])

    def test_render_mode_can_be_set_before_bt(self):
        source=self.source_with_old_ocr('tr-outside.pdf',
            b'q 3 Tr BT /helv 10 Tf 20 20 Td (Obsolete) Tj ET Q')
        r=self.root/'tr-outside';r.mkdir()
        plan=copy.deepcopy(self.plan);plan['source_sha256']=o.sha(source)
        o.dump(r/'plan.json',plan)
        result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',
            str(source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),
            '--output',str(r/'result.pdf')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertTrue(json.loads((r/'work/validation.json').read_text())['pass'])
        with fitz.open(r/'result.pdf') as doc:
            self.assertNotIn('Obsolete',doc[0].get_text())
        self.assertEqual(o.sha(source),plan['source_sha256'])

    def test_render_mode_restored_by_Q(self):
        source=self.source_with_old_ocr('tr-restored.pdf',
            b'q 3 Tr BT /helv 10 Tf 20 20 Td (Hidden) Tj ET Q '
            b'BT /helv 10 Tf 20 35 Td (Visible) Tj ET')
        with fitz.open(source) as doc:
            with self.assertRaisesRegex(ValueError,'visible or nonstandard'):
                o.source_preflight(doc)
            with self.assertRaisesRegex(ValueError,r'Page 1, operator Tj: only invisible'):
                o.strip_ocr(doc,doc[0])

    def test_invalid_mode_and_text_show_outside_bt_rejected(self):
        for i,(ops,err) in enumerate((
            (b'3.5 Tr BT /helv 10 Tf (X) Tj ET','invalid text rendering mode'),
            (b'3 Tr (X) Tj','unexpected text operator outside BT/ET'),
        )):
            with self.subTest(err=err):
                source=self.source_with_old_ocr(f'bad-tr-{i}.pdf',ops)
                with fitz.open(source) as doc:
                    with self.assertRaisesRegex(ValueError,err):
                        o.strip_ocr(doc,doc[0])

    def test_transform_line_state_and_font_can_be_preserved(self):
        # The path after ET must still use the translated geometry, width,
        # and miter limit even though the old text and its font are removed.
        source=self.source_with_old_ocr('state.pdf',
            b'q /helv 10 Tf 3 Tr BT 0 0 Td 1 0 0 1 8 12 cm 3 w 1.4 M '
            b'(Obsolete) Tj ET 10 10 m 16 32 l 23 10 l S Q')
        r=self.root/'state';r.mkdir()
        plan=copy.deepcopy(self.plan);plan['source_sha256']=o.sha(source)
        o.dump(r/'plan.json',plan)
        result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',
            str(source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),
            '--output',str(r/'result.pdf')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertTrue(json.loads((r/'work/validation.json').read_text())['pass'])
        with fitz.open(r/'result.pdf') as doc:
            self.assertNotIn('Obsolete',doc[0].get_text())
        self.assertEqual(o.sha(source),plan['source_sha256'])

    def test_malformed_font_and_line_state_rejected(self):
        for i,(ops,err) in enumerate((
            (b'(not a name) 10 Tf','invalid font selection'),
            (b'BT 1 2 cm ET','invalid graphics-state operands'),
            (b'BT -1 w ET','invalid line parameter'),
            (b'BT .5 M ET','invalid line parameter'),
        )):
            with self.subTest(err=err):
                source=self.source_with_old_ocr(f'bad-state-{i}.pdf',ops)
                with fitz.open(source) as doc:
                    with self.assertRaisesRegex(ValueError,err):
                        o.strip_ocr(doc,doc[0])

    def test_pdfminer_diagnostic_classifies_not_rewrites(self):
        for got,kind in [
            ('A\nB\nC','group_separators'),
            ('A B\n\nC','line_breaks_or_whitespace'),
            ('B\nA\n\nC','reading_order'),
            ('D\nB\n\nC','text_or_tokenization'),
        ]:
            with self.subTest(kind=kind):
                detail=o.pdfminer_group_mismatch('A\nB\n\nC',got)
                self.assertEqual(detail['mismatch'],kind)
                self.assertGreaterEqual(detail['first_differing_line'],1)

    def test_fail_closed_on_geometry_conflict(self):
        r=self.root/'conflict';r.mkdir();p=copy.deepcopy(self.plan);g=p['pages'][0]['groups'][0];g['figures']=[];g['bbox']=[30,40,360,400];g['fields']=[];g['lines']=[{'text':'Pierwszy wiersz','bbox':[35,50,135,63]},{'text':'Drugi wiersz','bbox':[35,300,135,313]}]
        o.dump(r/'plan.json',p);result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',str(self.source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),'--output',str(r/'result.pdf'),'--md',str(r/'result.md')],capture_output=True,text=True)
        self.assertEqual(result.returncode,2,result.stdout+result.stderr);self.assertFalse((r/'result.pdf').exists());self.assertFalse((r/'result.md').exists());report=json.loads((r/'work/validation.json').read_text());self.assertFalse(report['pass']);self.assertTrue(any(c['check']=='native_exact_groups' and c['pass'] for c in report['checks']));self.assertTrue(any(c['check']=='pdfminer_exact_groups' and not c['pass'] and c['mismatch']=='group_separators' and c['first_differing_line']==2 for c in report['checks']))


if __name__=='__main__':unittest.main(verbosity=2)
