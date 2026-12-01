"""Generate a publication-first academic CV from public profile data."""
from pathlib import Path
from html import escape
import json
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT=Path(__file__).resolve().parent.parent
p=json.loads((ROOT/'data/profile.json').read_text(encoding='utf-8'))
OUT=ROOT/'Heeyeon_Kim_CV.pdf'
INK=colors.HexColor('#202423'); MUTED=colors.HexColor('#62666b'); ACCENT=colors.HexColor('#812a3e')
W=504
styles={
 'body':ParagraphStyle('Body',fontName='Helvetica',fontSize=10.1,leading=12.8,textColor=INK,spaceAfter=2),
 'small':ParagraphStyle('Small',fontName='Helvetica',fontSize=9.2,leading=11.8,textColor=MUTED,spaceAfter=1),
 'heading':ParagraphStyle('Heading',fontName='Helvetica-Bold',fontSize=10.8,leading=14,textColor=ACCENT,spaceBefore=12,spaceAfter=6,keepWithNext=True),
 'sub':ParagraphStyle('Subheading',fontName='Helvetica-Bold',fontSize=9.8,leading=12.3,textColor=INK,spaceBefore=6,spaceAfter=5,keepWithNext=True),
 'title':ParagraphStyle('Title',fontName='Helvetica-Bold',fontSize=27,leading=31,textColor=INK,spaceAfter=5),
 'role':ParagraphStyle('Role',fontName='Helvetica-Bold',fontSize=10.2,leading=12.8,textColor=INK,spaceAfter=1,keepWithNext=True),
 'date':ParagraphStyle('Date',fontName='Helvetica',fontSize=9.2,leading=12.8,textColor=MUTED,alignment=2),
 'pub':ParagraphStyle('Publication',fontName='Helvetica-Bold',fontSize=10.0,leading=12.4,textColor=INK,spaceAfter=2),
 'code':ParagraphStyle('Code',fontName='Helvetica',fontSize=9.1,leading=12.4,textColor=MUTED),
}
def esc(t): return escape(str(t).replace('\u2011','-'),quote=False)
def para(t,style='body',markup=False): return Paragraph(t if markup else esc(t),styles[style])
def heading(t): return para(t.upper(),'heading')
def own_name(t): return esc(t).replace(esc(p['name']),'<b>'+esc(p['name'])+'</b>')
def link(label,url): return f'<link href="{escape(url,quote=True)}" color="#812a3e">[{esc(label)}]</link>'
def dated(left,right,markup=False):
    table=Table([[para(left,'role',markup),para(right,'date')]],colWidths=[W-119,119],hAlign='LEFT')
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),1)]))
    table.keepWithNext=True
    return table

def publication(code,title,authors,venue,urls=(),note=None,note_inline=False):
    body=[para(title+'.','pub'),para(own_name(authors),'body',True)]
    venue_html='<i>'+esc(venue)+'</i>'
    if urls: venue_html+='  '+'  '.join(link(label,url) for label,url in urls)
    if note and note_inline: venue_html+='  '+esc(note)
    body.append(para(venue_html,'small',True))
    if note and not note_inline: body.append(para(note,'small'))
    table=Table([[para('['+code+']','code'),body]],colWidths=[29,W-29],hAlign='LEFT')
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)]))
    return [table,Spacer(1,5)]

story=[para(p['name'],'title')]
contact=f'<link href="{p["website"]}" color="#812a3e">Homepage</link>  |  <link href="mailto:{p["email"]}" color="#812a3e">{esc(p["email"])}</link>  |  {esc(p["phone"])}'
story.extend([para(contact,'small',True),heading('Research Interests'),para(p['research_interests'])])
story.extend([heading('Education'),para(p['education_heading'],'role')])
for x in p['education']:
    story.append(dated(x['degree'],x['dates']))
    story.extend(para(t,'small') for t in x['details'])
    story.append(Spacer(1,3))

m=p['manuscript']
story.extend([heading('Publications'),para(m['section_title'],'sub')])
story += publication(m.get('cv_id','M1'),m['title'],m['authors'].rstrip('.')+'.',m['status']+'.',
                     [('Demo video',m['video_url'])])
for category,label in [('hci','HCI conference papers'),('collaboration','Interdisciplinary collaboration')]:
    papers=[x for x in p['publications'] if x.get('category','hci')==category]
    if not papers: continue
    story.append(para(label,'sub'))
    for x in papers:
        urls=[('DOI','https://doi.org/'+x['doi'])] if x.get('doi') else []
        story += publication(x['cv_id'],x['title'],x['authors'].rstrip('.')+'.',x['venue'],urls,x.get('note'),x.get('note_inline',False))

story.extend([PageBreak(),heading('Experience')])
for x in p['experience']:
    label=esc(x.get('institution_full',x['institution']))+' <font name="Helvetica" size="9.2" color="#62666b">| '+esc(x['role'])+'</font>'
    block=[dated(label,x['dates'],True),para(' '.join(x['bullets']))]
    story += [KeepTogether(block),Spacer(1,3)]
for x in p['additional_experience']:
    label=esc(x['institution'])+' <font name="Helvetica" size="9.2" color="#62666b">| '+esc(x['role'])+'</font>'
    block=[dated(label,x['dates'],True),para(x['description'],'body')]
    story += [KeepTogether(block),Spacer(1,3)]

story.extend([heading('Demos and Workshops')])
for x in p.get('cv_presentations',[]):
    urls=[('Video' if x['cv_id'].startswith('D') else 'Workshop',x['url'])] if x.get('url') else []
    story += publication(x['cv_id'],x['title'],x['authors'],x['venue'],urls,x.get('note'))

story.append(heading('Awards and Scholarships'))
for award in p['awards']:
    story += [KeepTogether([dated(award['title'],award['year']),para(award['detail'],'small')]),Spacer(1,2)]

# A trailing spacer can create an otherwise empty page when the final entry fits exactly.
while story and isinstance(story[-1], Spacer):
    story.pop()

def footer(canvas,doc):
    canvas.saveState(); canvas.setFillColor(MUTED); canvas.setFont('Helvetica',8)
    canvas.drawString(54,24,p['name']+'  |  Curriculum Vitae')
    canvas.drawRightString(letter[0]-54,24,str(doc.page))
    if doc.page>1:
        canvas.drawString(54,770,p['name'].upper())
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=letter,rightMargin=48,leftMargin=48,topMargin=33,bottomMargin=33,
                      title='Heeyeon Kim Curriculum Vitae',author='Heeyeon Kim',
                      subject='Human-computer interaction, XR, and embodied interaction')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print('Generated',OUT)
