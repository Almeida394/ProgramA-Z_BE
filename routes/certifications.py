import json
from flask import Blueprint, jsonify, request
from database import query_db, execute_db
from middleware import token_required

certifications_bp = Blueprint('certifications', __name__)

@certifications_bp.route('/', methods=['GET'])
@token_required
def get_certifications(current_user):
    certs = query_db("""
        SELECT c.*, l.name as language_name, l.icon as language_icon, 
               CASE WHEN uc.id IS NOT NULL THEN 1 ELSE 0 END as completed,
               uc.unlocked_at
        FROM certifications c
        JOIN languages l ON c.language_id = l.id
        LEFT JOIN user_certifications uc ON c.id = uc.certification_id AND uc.user_id = ?
    """, (current_user['id'],))
    
    result = []
    for c in certs:
        c_dict = dict(c)
        c_dict['requirements'] = json.loads(c_dict['requirements_json'])
        # Mock completion status for requirements for demo purposes
        # In a real app this would check actual completion state
        c_dict['requirements_progress'] = [1 if c_dict['completed'] else 0 for _ in c_dict['requirements']]
        del c_dict['requirements_json']
        result.append(c_dict)
        
    return jsonify(result)

@certifications_bp.route('/<int:cert_id>/check', methods=['POST'])
@token_required
def check_certification(current_user, cert_id):
    # In a real app this would verify reqs
    unlock = True
    
    if unlock:
        try:
            execute_db("INSERT OR IGNORE INTO user_certifications (user_id, certification_id) VALUES (?, ?)",
                      (current_user['id'], cert_id))
            return jsonify({'message': 'Certification unlocked!'})
        except Exception as e:
             return jsonify({'message': 'Failed to unlock'}), 500
    
    return jsonify({'message': 'Requirements not met'}), 400
