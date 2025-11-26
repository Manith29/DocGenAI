import jwt
import hashlib
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from database import get_db
import os

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token(user_id, username):
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        return f(payload, *args, **kwargs)
    return decorated

def register_user(username, password):
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            hashed_pw = hash_password(password)
            cursor.execute(
                'INSERT INTO users (username, password) VALUES (?, ?)',
                (username, hashed_pw)
            )
            user_id = cursor.lastrowid
            return {'user_id': user_id, 'username': username}
        except sqlite3.IntegrityError:
            return None

def login_user(username, password):
    with get_db() as conn:
        cursor = conn.cursor()
        hashed_pw = hash_password(password)
        cursor.execute(
            'SELECT id, username FROM users WHERE username = ? AND password = ?',
            (username, hashed_pw)
        )
        user = cursor.fetchone()
        if user:
            return {'user_id': user[0], 'username': user[1]}
        return None
