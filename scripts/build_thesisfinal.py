#!/usr/bin/env python3
"""Convert the current thesis source to the supplied Schreyer Word template.

Run with .venv-oct11/bin/python scripts/build_thesisfinal.py.
Requires python-docx, pypandoc_binary and Pillow. The original PDF/source are
unchanged. Optional title-page values live in docs/thesis/thesisfinal-metadata.json.
"""
from __future__ import annotations
import copy
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image
import pypandoc

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'docs/thesis_template.docx'
SOURCE = ROOT / 'docs/thesis/thesis.md'
OUTPUT = ROOT / 'docs/thesis/thesisfinal.docx'
METADATA = ROOT / 'docs/thesis/thesisfinal-metadata.json'
DEFAULTS = {
 'author': 'Viraj Mishra',
 'title': 'Detecting Explicit Prompt Injection through Typed First-Order Logic Normalization',
 'subtitle': 'Strengths and Limits of Intent-Based Detection',
 'graduation': '[Graduation semester and year]',
 'honors_area': 'Computer Science',
 'supervisor': 'Dr. Suman Saha',
 'supervisor_title': '[Supervisor faculty title]',
 'honors_adviser': '[Thesis honors adviser name]',
 'honors_adviser_title': '[Honors adviser faculty title]',
 'acknowledgements': 'I thank my thesis supervisor, Dr. Suman Saha, for his guidance and feedback throughout this project. Our weekly meetings, beginning in January 2026 and continuing through the summer and fall, helped shape the research direction, experimental design, and presentation of the findings.',
 'ai_disclosure': 'Generative AI tools, including ChatGPT, Codex, and Claude Code, assisted with research and manuscript preparation. Assistance included drafting and revision, experiment and analysis code, figure preparation, and guided review of sampled examples. The guided reviews are described in the methods and are not independent blinded annotations. The language models used as experimental normalizers, victims, and adaptive attackers are documented separately in the study design. The author is responsible for reviewing the material and for the study design, reported results, interpretations, and final manuscript.'
}


def text(x):
 if isinstance(x,list): return ''.join(map(text,x))
 if not isinstance(x,dict): return ''
 t=x.get('t'); c=x.get('c')
 if t=='Str': return c
 if t in ('Space','SoftBreak','LineBreak'): return ' '
 if t=='Code': return c[1]
 if t=='Math': return c[1]
 if t in ('RawInline','RawBlock'): return ''
 if t in ('Link','Image'): return text(c[1])
 return text(c)


def strings(s): return [{'t':'Str','c':s}]


def visit(x,fn):
 if isinstance(x,list): return [visit(v,fn) for v in x]
 if isinstance(x,dict):
  x={k:visit(v,fn) for k,v in x.items()}
  return fn(x)
 return x


def xml(tag,**attrs):
 e=OxmlElement('w:'+tag)
 for k,v in attrs.items():e.set(qn('w:'+k),str(v))
 return e


def field(p,code,result='1'):
 r=p.add_run(); r._r.append(xml('fldChar',fldCharType='begin'))
 r=p.add_run(); e=xml('instrText'); e.set(qn('xml:space'),'preserve'); e.text=' '+code+' ';r._r.append(e)
 p.add_run()._r.append(xml('fldChar',fldCharType='separate'))
 p.add_run(result)
 p.add_run()._r.append(xml('fldChar',fldCharType='end'))


def bookmark(p,name,n):
 p._p.insert(1 if p._p.pPr is not None else 0,xml('bookmarkStart',id=n,name=name));p._p.append(xml('bookmarkEnd',id=n))


def section_setup(s,fmt=None):
 s.page_width=Inches(8.5);s.page_height=Inches(11)
 s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Inches(1)
 s.header_distance=Inches(.5);s.footer_distance=Inches(.5)
 s.different_first_page_header_footer=False
 for part in (s.header,s.footer,s.first_page_header,s.first_page_footer):
  part.is_linked_to_previous=False
  for p in part.paragraphs:
   for child in list(p._p): p._p.remove(child)
 if fmt:
  old=s._sectPr.find(qn('w:pgNumType'))
  if old is not None:s._sectPr.remove(old)
  s._sectPr.append(xml('pgNumType',fmt=fmt,start=1))
  p=s.header.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
  p.paragraph_format.first_line_indent=Inches(0);p.paragraph_format.line_spacing=1
  field(p,'PAGE')


def main():
 meta=DEFAULTS | (json.loads(METADATA.read_text()) if METADATA.exists() else {})
 pandoc=pypandoc.get_pandoc_path()
 ast=json.loads(subprocess.check_output([pandoc,str(SOURCE),'-t','json']))
 labels={}; counts=[0,0,0]; caps=[]; heading_records=[]
 fig=tab=0
 # Assign numbers before replacing cross-references, including forward ones.
 for b in ast['blocks']:
  if b['t']=='Header':
   level,attr,inline=b['c']; title=text(inline)
   if level==1:
    if 'unnumbered' not in attr[1]:counts=[counts[0]+1,0,0]
    number=str(counts[0]) if 'unnumbered' not in attr[1] else ''
   else:
    counts[level-1]+=1
    for i in range(level,3):counts[i]=0
    number='.'.join(map(str,counts[:level]))
   if number: labels[attr[0]]=number
   elif title.startswith('Appendix '):labels[attr[0]]=title[9:10]
   heading_records.append((b,number,title))
  if b['t'] in ('Figure','Table') and b['c'][1][1]:
   kind=b['t']; fig+=kind=='Figure';tab+=kind=='Table'
   n=fig if kind=='Figure' else tab
   cap=b['c'][1][1]
   def findlabels(x):
    if x.get('t')=='RawInline':
     for name in re.findall(r'\\label\{([^}]+)\}',x['c'][1]):labels[name]=str(n)
    return x
   visit(cap,findlabels)
   caps.append((kind,n,cap))

 def clean(x):
  if x.get('t') in ('RawInline','RawBlock'):
   raw=x['c'][1]
   m=re.fullmatch(r'\\ref\{([^}]+)\}',raw)
   if m:
    if m[1] not in labels:raise ValueError('Unknown reference '+m[1])
    return {'t':'Str','c':labels[m[1]]}
   if raw.startswith('\\newline'):return {'t':'LineBreak'}
   if raw.startswith(('\\label','\\Needspace','\\FloatBarrier','\\appendix')):return {'t':'Str','c':''}
   raise ValueError('Unsupported raw content '+raw)
  return x
 ast=visit(ast,clean)
 for b in ast['blocks']:
  if b['t']=='Header':
   level,attr,inline=b['c'];title=text(inline)
   # Methods and Results deliberately reuse titles; match the unique anchor,
   # otherwise Results headings inherit Methods numbers.
   record=next(r for r in heading_records if r[0]['c'][1][0]==attr[0])
   number=record[1]
   if number:b['c'][2]=strings(('Chapter '+number+'. ' if level==1 else number+' '))+inline
   elif title=='References':b['c'][2]=strings('Bibliography')
 # Emit captions explicitly, so Word gets editable caption paragraphs and indices.
 blocks=[];f=t=0;abstract=[];in_abstract=False;caption_records=[]
 for b in ast['blocks']:
  if b['t']=='Header' and text(b['c'][2])=='Abstract':in_abstract=True;continue
  if in_abstract and b['t']=='Header':in_abstract=False
  if in_abstract:
   abstract.append(b);continue
  if b['t']=='Str':continue
  if b['t'] in ('Figure','Table') and b['c'][1][1]:
   kind=b['t'];f+=kind=='Figure';t+=kind=='Table';n=f if kind=='Figure' else t
   inline=b['c'][1][1][0]['c']
   full=text(inline).strip()
   short=re.split(r'(?<=\.)\s',full,maxsplit=1)[0]
   anchor=f'{kind.lower()}_{n}'
   caption_records.append({'kind':kind,'number':n,'text':full,'short':short,'anchor':anchor})
   cp={'t':'Div','c':[['',[''],[['custom-style',kind+' Caption']]],[{'t':'Para','c':strings(f'{kind} {n}. ')+inline}]]}
   if kind=='Figure':
    content=b['c'][2]
    def imageclean(x):
     if x.get('t')=='Image':
      x['c'][1]=[];x['c'][2][1]=''
      path=ROOT/'docs/thesis'/x['c'][2][0]
      with Image.open(path) as im:w,h=im.size
      width=min(6.5,6.6*w/h)
      x['c'][0][2]=[['width',f'{width:.4f}in']]
     return x
    blocks.extend(visit(content,imageclean));blocks.append(cp)
   else:
    b['c'][1]=[None,[]]
    blocks.append(cp);blocks.append(b)
  else:blocks.append(b)
 ast['meta']={};ast['blocks']=abstract+blocks
 with tempfile.TemporaryDirectory(prefix='thesisfinal-') as tmp:
  tmp=Path(tmp);j=tmp/'body.json';j.write_text(json.dumps(ast))
  bodypath=tmp/'body.docx'
  subprocess.run([pandoc,str(j),'-f','json','-o',str(bodypath),'--reference-doc',str(TEMPLATE),'--resource-path',str(ROOT/'docs/thesis')+':'+str(ROOT)],check=True,cwd=ROOT)
  d=Document(bodypath)
  # Pandoc may duplicate template caption style IDs or reference undefined defaults.
  seen=set()
  for style in list(d.styles):
   if style.style_id in seen:style.element.getparent().remove(style.element)
   else:seen.add(style.style_id)
  for name in ['Body Text','First Paragraph','Compact']:
   if name not in d.styles:d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
  # Preserve the template styles, replace its sample content with actual front matter.
  body_elements=list(d._element.body)
  abstract_elements=[]
  while body_elements and not (body_elements[0].tag==qn('w:p') and body_elements[0].find('w:pPr/w:pStyle',{'w':qn('w:p').split('}')[0][1:]}) is not None and body_elements[0].find('w:pPr/w:pStyle',{'w':qn('w:p').split('}')[0][1:]}).get(qn('w:val'))=='Heading1'):
   el=body_elements.pop(0)
   if el.tag!=qn('w:sectPr'):abstract_elements.append(el)
  for el in list(d._element.body):
   if el.tag!=qn('w:sectPr'):d._element.body.remove(el)
  # All explicit heading numbers are fixed to the PDF's numbering.
  for name in ['Heading 1','Heading 2','Heading 3']:
   s=d.styles[name];ppr=s.element.get_or_add_pPr()
   for el in list(ppr):
    if el.tag==qn('w:numPr'):ppr.remove(el)
   s.paragraph_format.first_line_indent=Inches(0)
  d.styles['Normal'].font.name='Times New Roman'
  d.styles['Normal'].paragraph_format.widow_control=True
  for name in ['Body Text','First Paragraph','Compact']:
   if name in d.styles:
    s=d.styles[name];s.base_style=d.styles['Normal'];s.font.name='Times New Roman';s.font.size=Pt(11)
    s.paragraph_format.line_spacing=2;s.paragraph_format.space_after=Pt(0)
  for name in ['FigureCaption','TableCaption']:
   s=d.styles[name];s.base_style=d.styles['Caption'];s.font.name='Times New Roman';s.font.size=Pt(9);s.font.color.rgb=RGBColor(0,0,0);s.font.bold=False
   s.paragraph_format.first_line_indent=Inches(0);s.paragraph_format.line_spacing=1
   s.paragraph_format.space_before=Pt(6);s.paragraph_format.space_after=Pt(8)
   s.paragraph_format.keep_with_next=name=='TableCaption'
  for name in ['Source Code','Verbatim Char']:
   if name in d.styles:
    d.styles[name].font.name='DejaVu Sans Mono';d.styles[name].font.size=Pt(8)
    if name=='Source Code':
     d.styles[name].paragraph_format.first_line_indent=Inches(0);d.styles[name].paragraph_format.line_spacing=1
  for name in ['Part title','TOC Heading']:
   if name in d.styles:d.styles[name].paragraph_format.first_line_indent=Inches(0)
  section_setup(d.sections[0])
  def addp(s='',style=None,center=False,before=0,after=0,size=12):
   p=d.add_paragraph(s,style=style or 'Default');p.paragraph_format.first_line_indent=Inches(0);p.paragraph_format.line_spacing=1
   p.paragraph_format.space_before=Pt(before);p.paragraph_format.space_after=Pt(after)
   if center:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
   for r in p.runs:r.font.size=Pt(size)
   return p
  addp('THE PENNSYLVANIA STATE UNIVERSITY',center=True,after=10)
  addp('SCHREYER HONORS COLLEGE',center=True,after=35)
  p=addp(meta['title'],center=True,after=10);p.runs[0].bold=True
  addp(meta['subtitle'],center=True,after=24)
  addp(meta['author'],center=True,after=10)
  addp(meta['graduation'],center=True,after=30)
  for line in ['A thesis','submitted in partial fulfillment','of the Schreyer Honors College requirements','for honors in '+meta['honors_area']]:addp(line,center=True,after=5)
  addp('Reviewed and approved by the following:',center=True,before=30,after=16)
  for person,title,role in [(meta['supervisor'],meta['supervisor_title'],'Thesis Supervisor'),(meta['honors_adviser'],meta['honors_adviser_title'],'Thesis Honors Adviser')]:
   addp(re.sub(r'^Dr\.\s+', '', person),center=True,after=3)
   addp(title,center=True,after=3);addp(role,center=True,after=14)
  section_setup(d.add_section(WD_SECTION_START.NEW_PAGE),'lowerRoman')
  # The abstract must not appear in the contents. Give its title a distinct
  # style outside both the heading outline and the explicit TOC style list.
  abstract_style=d.styles.add_style('Abstract Title',WD_STYLE_TYPE.PARAGRAPH)
  abstract_style.base_style=d.styles['Part title']
  abstract_style.element.get_or_add_pPr().append(xml('outlineLvl',val=9))
  addp('ABSTRACT','Abstract Title',after=18)
  for el in abstract_elements:d._element.body.insert(-1,el)
  def front(title):
   p=addp(title,'Part title',after=18);p.paragraph_format.page_break_before=True
   return p
  toc_heading=front('Table of Contents')
  if 'TOC Heading' not in d.styles:
   d.styles.add_style('TOC Heading',WD_STYLE_TYPE.PARAGRAPH).base_style=d.styles['Part title']
  toc_style=d.styles['TOC Heading']
  toc_style.base_style=d.styles['Part title']
  toc_style.font.name='Times New Roman';toc_style.font.size=Pt(13)
  toc_style.font.bold=True;toc_style.font.color.rgb=RGBColor(0,0,0)
  toc_style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
  toc_heading.style=d.styles['TOC Heading']
  p=addp();field(p,'TOC \\o "1-3" \\h \\z \\u \\t "Part title,1"','[Update table of contents]')
  for kind,heading in [('Figure','List of Figures'),('Table','List of Tables')]:
   front(heading)
   for rec in caption_records:
    if rec['kind']!=kind:continue
    p=addp(f'{kind} {rec["number"]}. {rec["short"]}',size=11,after=5)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    p.add_run('\t');field(p,'PAGEREF '+rec['anchor']+' \\h')
  front('AI Disclosure');d.add_paragraph(meta['ai_disclosure'])
  front('Acknowledgements');d.add_paragraph(meta['acknowledgements'])
  section_setup(d.add_section(WD_SECTION_START.NEW_PAGE),'decimal')
  for el in body_elements:
   if el.tag!=qn('w:sectPr'):d._element.body.insert(-1,el)
  # Fix typography, section starts, caption anchors and table pagination.
  cap_index=0
  for p in d.paragraphs:
   name=p.style.name
   if name=='Heading 1':p.paragraph_format.page_break_before=not p.text.startswith('Chapter 1.')
   if name.startswith('Heading'):
    p.paragraph_format.keep_with_next=True;p.paragraph_format.first_line_indent=Inches(0)
   if name in ['FigureCaption','TableCaption']:
    rec=caption_records[cap_index];cap_index+=1
    assert p.text.startswith(f'{rec["kind"]} {rec["number"]}.')
    bookmark(p,rec['anchor'],5000+cap_index)
   if p._p.findall('.//'+qn('w:drawing')):
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
    p.paragraph_format.first_line_indent=Inches(0);p.paragraph_format.line_spacing=1
   if name=='Source Code':
    p.paragraph_format.line_spacing=1;p.paragraph_format.first_line_indent=Inches(0)
  assert cap_index==len(caption_records), (cap_index,len(caption_records),sorted(set(p.style.name for p in d.paragraphs)))
  for table in d.tables:
   table.autofit=False
   borders=xml('tblBorders')
   for side in ['top','bottom']:borders.append(xml(side,val='single',sz=6,color='777777'))
   table._tbl.tblPr.append(borders)
   nc=len(table.columns)
   for col in table.columns:col.width=Inches(6.5/nc)
   for i,row in enumerate(table.rows):
    row._tr.get_or_add_trPr().append(xml('cantSplit'))
    if i==0:row._tr.get_or_add_trPr().append(xml('tblHeader'))
    method_row=i>0 and (row.cells[0].text.startswith(('Typed intent', 'C0 ', 'C1 ', 'C2 ')) or row.cells[0].text=='Typed authorization and span removal')
    for cell in row.cells:
     if method_row:cell._tc.get_or_add_tcPr().append(xml('shd',val='clear',fill='EEEEEE'))
     cell.width=Inches(6.5/nc)
     for p in cell.paragraphs:
      pf=p.paragraph_format;pf.line_spacing=1;pf.space_before=Pt(3);pf.space_after=Pt(3);pf.first_line_indent=Inches(0)
      # Prevent inherited "keep next" from binding whole tables together.
      pf.keep_with_next=i==0
      for r in p.runs:r.font.size=Pt(9 if nc<=5 else 8)
      if i==0:
       for r in p.runs:r.bold=True
  settings=d.settings.element
  update=settings.find(qn('w:updateFields'))
  if update is None:settings.append(xml('updateFields',val='true'))
  else:update.set(qn('w:val'),'true')
  # Remove sample highlights and comments carried in the template styles.
  for e in d._element.iter(qn('w:highlight')):e.getparent().remove(e)
  d.core_properties.title=meta['title'];d.core_properties.author=meta['author'];d.core_properties.subject=meta['subtitle']
  d.save(OUTPUT)
  report={
   'source_pdf':'docs/thesis/thesis.pdf',
   'source_pdf_sha256':hashlib.sha256((ROOT/'docs/thesis/thesis.pdf').read_bytes()).hexdigest(),
   'source_markdown':'docs/thesis/thesis.md',
   'template':'docs/thesis_template.docx',
   'output':'docs/thesis/thesisfinal.docx',
   'figures':fig,'tables':len(d.tables),'numbered_tables':tab,'chapters':7,'bibliographic_entries':43,
   'unresolved_title_page_fields':[k for k,v in meta.items() if v.startswith('[')],
   'notes':['Research results, references and appendix data preserved; editorial cross-references and template front matter included.','Page numbering: unnumbered title, lower-Roman front matter starting at i, Arabic chapters starting at 1.','Heading numbers are assigned by unique source anchor, including repeated Methods and Results titles.','AI disclosure adapted from the existing paper disclosure; author should review its scope.'],
  }
  (ROOT/'docs/thesis/thesisfinal-build.json').write_text(json.dumps(report,indent=2)+'\n')
  print(json.dumps(report,indent=2))

if __name__=='__main__':main()
