from flask import Blueprint, jsonify, request
from database import query_db, execute_db
from middleware import token_required

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/', methods=['GET'])
@token_required
def get_progress(current_user):
    # This would normally calculate completion percentage per language
    # For now returning basic stats
    return jsonify({'message': 'Overall progress data'})

@progress_bp.route('/lesson/<int:lesson_id>', methods=['POST'])
@token_required
def complete_lesson(current_user, lesson_id):
    # Award XP and mark complete
    try:
        xp_reward = 25
        execute_db("INSERT OR IGNORE INTO user_progress (user_id, lesson_id, completed) VALUES (?, ?, 1)", 
                  (current_user['id'], lesson_id))
        
        # Update user XP
        execute_db("UPDATE users SET xp = xp + ? WHERE id = ?", (xp_reward, current_user['id']))
        
        # Simple level up check (every 500 XP = 1 level)
        execute_db("UPDATE users SET level = (xp / 500) + 1 WHERE id = ?", (current_user['id'],))
        
        # Get updated user
        updated = query_db("SELECT xp, level FROM users WHERE id = ?", (current_user['id'],), one=True)
        return jsonify({'message': 'Lesson completed', 'xp_gained': xp_reward, 'new_xp': updated['xp'], 'level': updated['level']})
    except Exception as e:
        return jsonify({'message': 'Failed to complete lesson'}), 500

@progress_bp.route('/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    # Fetch user's total completed items
    lessons_count = query_db("SELECT count(*) as count FROM user_progress WHERE user_id = ? AND completed = 1", (current_user['id'],), one=True)
    completed_ids = query_db("SELECT lesson_id FROM user_progress WHERE user_id = ? AND completed = 1", (current_user['id'],))
    completed_ids = [row['lesson_id'] for row in completed_ids]

    certs = query_db("SELECT count(*) as count FROM user_certifications WHERE user_id = ?", (current_user['id'],), one=True)
    projects = 0 # would join user_projects if implemented
    
    return jsonify({
        'xp': current_user['xp'],
        'level': current_user['level'],
        'lessons_completed': lessons_count['count'],
        'completed_lesson_ids': completed_ids,
        'certs_earned': certs['count'],
        'projects_completed': projects
    })
@progress_bp.route('/stats/languages', methods=['GET'])
@token_required
def get_language_stats(current_user):
    languages = query_db("SELECT id, name FROM languages")
    stats = []
    
    for lang in languages:
        # Total lessons for this language
        total_lessons = query_db("""
            SELECT count(le.id) as count 
            FROM lessons le 
            JOIN modules m ON le.module_id = m.id 
            WHERE m.language_id = ?
        """, (lang['id'],), one=True)['count']
        
        # Completed lessons for this language by current user
        completed_lessons = query_db("""
            SELECT count(up.id) as count 
            FROM user_progress up 
            JOIN lessons le ON up.lesson_id = le.id 
            JOIN modules m ON le.module_id = m.id 
            WHERE up.user_id = ? AND m.language_id = ? AND up.completed = 1
        """, (current_user['id'], lang['id']), one=True)['count']
        
        percentage = 0
        if total_lessons > 0:
            percentage = round((completed_lessons / total_lessons) * 100)
            
        stats.append({
            'name': lang['name'],
            'total': total_lessons,
            'completed': completed_lessons,
            'percentage': percentage
        })
        
    return jsonify(stats)
