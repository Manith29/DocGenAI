from docx import Document
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt
from database import get_db
import os

def generate_docx(project_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT title, topic FROM projects WHERE id = ?', (project_id,))
        project = cursor.fetchone()
        
        cursor.execute(
            'SELECT title, content FROM sections WHERE project_id = ? ORDER BY section_index',
            (project_id,)
        )
        sections = cursor.fetchall()
    
    doc = Document()
    doc.add_heading(project['title'], 0)
    doc.add_paragraph(f"Topic: {project['topic']}")
    doc.add_paragraph()
    
    for section in sections:
        doc.add_heading(section['title'], 1)
        if section['content']:
            doc.add_paragraph(section['content'])
        doc.add_paragraph()
    
    os.makedirs('exports', exist_ok=True)
    filepath = f'exports/project_{project_id}.docx'
    doc.save(filepath)
    return filepath

def generate_pptx(project_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT title, topic FROM projects WHERE id = ?', (project_id,))
        project = cursor.fetchone()
        
        cursor.execute(
            'SELECT title, content FROM sections WHERE project_id = ? ORDER BY section_index',
            (project_id,)
        )
        sections = cursor.fetchall()
    
    prs = Presentation()
    prs.slide_width = PptxInches(10)
    prs.slide_height = PptxInches(7.5)
    
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = project['title']
    subtitle.text = project['topic']
    
    for section in sections:
        bullet_slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(bullet_slide_layout)
        shapes = slide.shapes
        
        title_shape = shapes.title
        body_shape = shapes.placeholders[1]
        
        title_shape.text = section['title']
        if section['content']:
            text_frame = body_shape.text_frame
            text_frame.text = section['content']
    
    os.makedirs('exports', exist_ok=True)
    filepath = f'exports/project_{project_id}.pptx'
    prs.save(filepath)
    return filepath
