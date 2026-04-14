from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import random
from config import Config
from database import query_db, execute_db
from middleware import token_required
from flask_mail import Message

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Preencha todos os campos'}), 400
        
    # Check existing
    existing = query_db("SELECT id FROM users WHERE username = ? OR email = ?", 
                       (data['username'], data['email']), one=True)
    if existing:
        return jsonify({'message': 'Utilizador ou email já em uso'}), 409
        
    hashed_pw = generate_password_hash(data['password'])
    
    try:
        user_id = execute_db("INSERT INTO users (username, email, password_hash, is_verified) VALUES (?, ?, ?, 1)",
                            (data['username'], data['email'], hashed_pw))
        
        return jsonify({
            'message': 'Conta criada com sucesso!', 
            'id': user_id
        }), 201
    except Exception as e:
        return jsonify({'message': 'Erro ao criar conta'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username_or_email = data.get('username')
    password = data.get('password')
    
    if not username_or_email or not password:
        return jsonify({'message': 'Introduza as credenciais'}), 400

    user = query_db("SELECT * FROM users WHERE username = ? OR email = ?", 
                   (username_or_email, username_or_email), one=True)
    
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'message': 'Utilizador ou password incorretos'}), 401
    
    token = jwt.encode({
        'id': user['id'],
        'username': user['username'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, Config.SECRET_KEY, algorithm='HS256')
    
    return jsonify({
        'token': token, 
        'user': {
            'id': user['id'],
            'username': user['username'],
            'xp': user['xp'],
            'level': user['level']
        }
    }), 200

@auth_bp.route('/me', methods=['GET'])
@token_required
def me(current_user):
    return jsonify({
        'id': current_user['id'],
        'username': current_user['username'],
        'email': current_user['email'],
        'xp': current_user['xp'],
        'level': current_user['level']
    })
