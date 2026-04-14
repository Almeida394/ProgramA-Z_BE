import json
from flask import Blueprint, jsonify
from database import query_db

languages_bp = Blueprint('languages', __name__)

@languages_bp.route('/', methods=['GET'])
def get_languages():
    langs = query_db("SELECT * FROM languages")
    result = []
    for l in langs:
        lang_dict = dict(l)
        lang_dict['tags'] = json.loads(lang_dict['tags'])
        result.append(lang_dict)
    return jsonify(result)

@languages_bp.route('/<int:id>/modules', methods=['GET'])
def get_language_modules(id):
    modules = query_db("SELECT * FROM modules WHERE language_id = ? ORDER BY number", (id,))
    result = []
    
    for mod in modules:
        mod_dict = dict(mod)
        lessons = query_db("SELECT * FROM lessons WHERE module_id = ? ORDER BY order_num", (mod['id'],))
        mod_dict['lessons'] = [dict(l) for l in lessons]
        result.append(mod_dict)
        
    return jsonify(result)
