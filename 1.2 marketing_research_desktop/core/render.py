from jinja2 import Template
import markdown2
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

def render_markdown_j2(template_path, ctx):
    with open(template_path,'r',encoding='utf-8') as f:
        tpl=Template(f.read())
    return tpl.render(**ctx)

def save_txt(path, text):
    with open(path,'w',encoding='utf-8') as f: f.write(text)

def save_pdf(path, md_text):
    styles=getSampleStyleSheet(); story=[]
    doc=SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=15*mm, bottomMargin=15*mm)
    html=markdown2.markdown(md_text)
    import re
    blocks=re.split(r"</p>|<h1>|</h1>|<h2>|</h2>|<h3>|</h3>|<ul>|</ul>|<li>|</li>|<br ?/?>", html)
    for b in blocks:
        bt=re.sub('<[^<]+?>','',b).strip()
        if not bt: continue
        story.append(Paragraph(bt, styles['Normal']))
        story.append(Spacer(1, 4*mm))
    doc.build(story)
