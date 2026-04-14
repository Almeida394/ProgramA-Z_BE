import json
from flask import Blueprint, jsonify, request
from database import query_db, execute_db
from middleware import token_required

challenges_bp = Blueprint('challenges', __name__)

@challenges_bp.route('/', methods=['GET'])
def get_challenges():
    challenges = query_db("SELECT * FROM challenges")
    
    result = []
    for c in challenges:
        c_dict = dict(c)
        c_dict['languages'] = json.loads(c_dict['languages_json'])
        del c_dict['languages_json']
        result.append(c_dict)
        
    # Optional status if logged in (this requires handling Authorization differently if it's optional)
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        # User is logged in, attach completion status
        # This is simplified. In a real app we'd decode token safely directly here or use a custom decorator
        pass 
        
    return jsonify(result)

@challenges_bp.route('/<int:id>/complete', methods=['POST'])
@token_required
def complete_challenge(current_user, id):
    challenge = query_db("SELECT * FROM challenges WHERE id = ?", (id,), one=True)
    if not challenge:
        return jsonify({'message': 'Challenge not found'}), 404
        
    try:
        execute_db("INSERT OR IGNORE INTO user_challenges (user_id, challenge_id, completed) VALUES (?, ?, 1)",
                  (current_user['id'], id))
        
        # Award XP
        execute_db("UPDATE users SET xp = xp + ? WHERE id = ?", (challenge['xp'], current_user['id']))
        execute_db("UPDATE users SET level = (xp / 500) + 1 WHERE id = ?", (current_user['id'],))
        
        user = query_db("SELECT xp, level FROM users WHERE id = ?", (current_user['id'],), one=True)
        return jsonify({
            'message': 'Challenge complete!', 
            'xp_earned': challenge['xp'],
            'new_xp': user['xp'],
            'level': user['level']
        })
    except Exception as e:
        return jsonify({'message': 'Failed to complete'}), 500
