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
    def test_fail_closed_on_geometry_conflict(self):
        r=self.root/'conflict';r.mkdir();p=copy.deepcopy(self.plan);g=p['pages'][0]['groups'][0];g['figures']=[];g['bbox']=[30,40,360,400];g['fields']=[];g['lines']=[{'text':'Pierwszy wiersz','bbox':[35,50,135,63]},{'text':'Drugi wiersz','bbox':[35,300,135,313]}]
        o.dump(r/'plan.json',p);result=subprocess.run([sys.executable,str(Path(o.__file__).resolve()),'build',str(self.source),'--plan',str(r/'plan.json'),'--work',str(r/'work'),'--output',str(r/'result.pdf'),'--md',str(r/'result.md')],capture_output=True,text=True)
        self.assertEqual(result.returncode,2,result.stdout+result.stderr);self.assertFalse((r/'result.pdf').exists());self.assertFalse((r/'result.md').exists());report=json.loads((r/'work/validation.json').read_text());self.assertFalse(report['pass']);self.assertTrue(any(c['check']=='native_exact_groups' and c['pass'] for c in report['checks']));self.assertTrue(any(c['check']=='pdfminer_exact_groups' and not c['pass'] for c in report['checks']))


if __name__=='__main__':unittest.main(verbosity=2)
