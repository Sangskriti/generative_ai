from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['POST'])
def signup():
    db = current_app.db
    data = request.json

    if not data.get('email') or not data.get('password'):
        return jsonify({"msg": "Email and password are required"}), 400
    if db.users.find_one({"email": data['email']}):
        return jsonify({"msg": "Email already registered"}), 409

    role = data.get('role', 'Viewer')
    hashed_password = generate_password_hash(data['password'])
    db.users.insert_one({
        "email": data['email'],
        "password": hashed_password,
        "role": role
    })

    return jsonify({"msg": f"Signup successful as {role}"}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    db = current_app.db
    data = request.json
    user = db.users.find_one({"email": data['email']})
    if not user or not check_password_hash(user['password'], data['password']):
        return jsonify({"msg": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user['_id']), expires_delta=timedelta(hours=1))
    return jsonify({"token": token, "role": user['role']}), 200