from functools import wraps
from flask import request, jsonify
import jwt
from config import Config
from database import query_db

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check if token is in headers
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
            
        try:
            # Decode token
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            
            # Get user from database
            user = query_db('SELECT * FROM users WHERE id = ?', (data['id'],), one=True)
            
            if not user:
                return jsonify({'message': 'Token is invalid!'}), 401
                
            # Use dictionary so we can pass it easily
            current_user = dict(user)
            
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except Exception:
            return jsonify({'message': 'Token is invalid!'}), 401
            
        return f(current_user, *args, **kwargs)
        
    return decorated
