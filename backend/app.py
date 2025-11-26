from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import json
import os
from database import init_db, get_db
from auth import register_user, login_user, generate_token, token_required
from gemini_service import generate_content, generate_outline, refine_content, generate_section_content
from document_service import generate_docx, generate_pptx

load_dotenv()

app = Flask(__name__)
CORS(app)

init_db()

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    user = register_user(username, password)
    if not user:
        return jsonify({'error': 'Username already exists'}), 409
    
    token = generate_token(user['user_id'], user['username'])
    return jsonify({'token': token, 'username': user['username']}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    user = login_user(username, password)
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = generate_token(user['user_id'], user['username'])
    return jsonify({'token': token, 'username': user['username']}), 200

@app.route('/api/projects', methods=['GET'])
@token_required
def get_projects(payload):
    user_id = payload['user_id']
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, title, doc_type, topic, created_at FROM projects WHERE user_id = ? ORDER BY created_at DESC',
            (user_id,)
        )
        projects = [dict(row) for row in cursor.fetchall()]
    return jsonify(projects), 200

@app.route('/api/projects', methods=['POST'])
@token_required
def create_project(payload):
    user_id = payload['user_id']
    data = request.json
    
    title = data.get('title')
    doc_type = data.get('doc_type')
    topic = data.get('topic')
    structure = data.get('structure', [])
    
    if not title or not doc_type or not topic:
        return jsonify({'error': 'Title, doc_type, and topic required'}), 400
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO projects (user_id, title, doc_type, topic, structure) VALUES (?, ?, ?, ?, ?)',
            (user_id, title, doc_type, topic, json.dumps(structure))
        )
        project_id = cursor.lastrowid
        
        for idx, section_title in enumerate(structure):
            cursor.execute(
                'INSERT INTO sections (project_id, section_index, title) VALUES (?, ?, ?)',
                (project_id, idx, section_title)
            )
    
    return jsonify({'project_id': project_id, 'message': 'Project created successfully'}), 201

@app.route('/api/projects/<int:project_id>', methods=['GET'])
@token_required
def get_project(payload, project_id):
    user_id = payload['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM projects WHERE id = ? AND user_id = ?',
            (project_id, user_id)
        )
        project = cursor.fetchone()
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        cursor.execute(
            'SELECT * FROM sections WHERE project_id = ? ORDER BY section_index',
            (project_id,)
        )
        sections = [dict(row) for row in cursor.fetchall()]
        
        project_dict = dict(project)
        project_dict['sections'] = sections
    
    return jsonify(project_dict), 200

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@token_required
def delete_project(payload, project_id):
    user_id = payload['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM projects WHERE id = ? AND user_id = ?', (project_id, user_id))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Project not found'}), 404
    
    return jsonify({'message': 'Project deleted successfully'}), 200

@app.route('/api/generate/outline', methods=['POST'])
@token_required
def api_generate_outline(payload):
    data = request.json
    topic = data.get('topic')
    doc_type = data.get('doc_type')
    num_items = data.get('num_items', 5)
    
    if not topic or not doc_type:
        return jsonify({'error': 'Topic and doc_type required'}), 400
    
    outline = generate_outline(topic, doc_type, num_items)
    if not outline:
        return jsonify({'error': 'Failed to generate outline'}), 500
    
    return jsonify({'outline': outline}), 200

@app.route('/api/generate/content', methods=['POST'])
@token_required
def api_generate_content(payload):
    data = request.json
    section_id = data.get('section_id')
    max_words = data.get('max_words', None)
    
    if not section_id:
        return jsonify({'error': 'Section ID required'}), 400
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sections WHERE id = ?', (section_id,))
        section = cursor.fetchone()
        
        if not section:
            return jsonify({'error': 'Section not found'}), 404
        
        cursor.execute('SELECT topic, doc_type FROM projects WHERE id = ?', (section['project_id'],))
        project = cursor.fetchone()
        
        # Get all sections for context
        cursor.execute(
            'SELECT id, title, content, section_index FROM sections WHERE project_id = ? ORDER BY section_index',
            (section['project_id'],)
        )
        all_sections = [dict(row) for row in cursor.fetchall()]
        
        # Find current section index
        current_index = next((i for i, s in enumerate(all_sections) if s['id'] == section_id), 0)
        
        # Set appropriate word limits
        if project['doc_type'] == 'pptx':
            if not max_words:
                max_words = 100  # Guidance for slides (not a hard limit)
        else:
            if not max_words:
                max_words = 250  # Guidance for documents
        
        # Generate content with full context
        content = generate_section_content(
            section['title'],
            project['topic'],
            project['doc_type'],
            all_sections,
            current_index,
            max_words
        )
        
        if not content:
            return jsonify({'error': 'Failed to generate content'}), 500
        
        cursor.execute(
            'UPDATE sections SET content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (content, section_id)
        )
    
    return jsonify({'content': content}), 200

@app.route('/api/sections/<int:section_id>/refine', methods=['POST'])
@token_required
def refine_section(payload, section_id):
    data = request.json
    refinement_prompt = data.get('prompt')
    
    if not refinement_prompt:
        return jsonify({'error': 'Refinement prompt required'}), 400
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT s.*, p.doc_type FROM sections s JOIN projects p ON s.project_id = p.id WHERE s.id = ?', (section_id,))
        section = cursor.fetchone()
        
        if not section or not section['content']:
            return jsonify({'error': 'Section not found or has no content'}), 404
        
        refined_content = refine_content(section['content'], refinement_prompt, section['doc_type'])
        
        if not refined_content:
            return jsonify({'error': 'Failed to refine content'}), 500
        
        cursor.execute(
            'UPDATE sections SET content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (refined_content, section_id)
        )
        
        cursor.execute(
            'INSERT INTO refinements (section_id, prompt) VALUES (?, ?)',
            (section_id, refinement_prompt)
        )
    
    return jsonify({'content': refined_content}), 200

@app.route('/api/sections/<int:section_id>/feedback', methods=['POST'])
@token_required
def add_feedback(payload, section_id):
    data = request.json
    feedback = data.get('feedback')
    comment = data.get('comment')
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO refinements (section_id, feedback, comment) VALUES (?, ?, ?)',
            (section_id, feedback, comment)
        )
    
    return jsonify({'message': 'Feedback saved'}), 200

@app.route('/api/projects/<int:project_id>/export', methods=['GET'])
@token_required
def export_project(payload, project_id):
    user_id = payload['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT doc_type FROM projects WHERE id = ? AND user_id = ?', (project_id, user_id))
        project = cursor.fetchone()
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
    
    try:
        if project['doc_type'] == 'docx':
            filepath = generate_docx(project_id)
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        else:
            filepath = generate_pptx(project_id)
            mimetype = 'application/vnd.openxmlformats-officedocument.presentationml.presentation'
        
        return send_file(filepath, mimetype=mimetype, as_attachment=True)
    except Exception as e:
        return jsonify({'error': f'Export failed: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
