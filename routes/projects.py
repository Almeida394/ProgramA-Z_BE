from flask import Blueprint, jsonify, request
from database import query_db

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/', methods=['GET'])
def get_projects():
    # Allow filtering via query params, e.g. ?language=1&category=Universitários
    lang_filter = request.args.get('language')
    cat_filter = request.args.get('category')
    
    query = """
        SELECT p.*, l.name as language_name, l.icon as language_icon
        FROM projects p
        JOIN languages l ON p.language_id = l.id
        WHERE 1=1
    """
    params = []
    
    if lang_filter:
        query += " AND p.language_id = ?"
        params.append(lang_filter)
        
    if cat_filter:
        query += " AND p.category = ?"
        params.append(cat_filter)
        
    projects = query_db(query, tuple(params))
    return jsonify([dict(p) for p in projects])
