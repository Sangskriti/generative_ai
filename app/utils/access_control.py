from flask_jwt_extended import get_jwt_identity
from functools import wraps
from flask import jsonify, current_app
from bson import ObjectId

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            db = current_app.db
            user_id = get_jwt_identity()
            user = db.users.find_one({"_id": ObjectId(user_id)})
            if not user or user['role'] not in allowed_roles:
                return jsonify({"msg": "Access Denied"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator