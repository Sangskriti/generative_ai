from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from bson import ObjectId
from app.utils.access_control import role_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/roles', methods=['GET', 'POST', 'DELETE'])
@jwt_required()
@role_required(['Admin'])
def manage_roles():
    db = current_app.db
    if request.method == 'GET':
        return jsonify(list(db.roles.find({}, {'_id': 0})))
    elif request.method == 'POST':
        data = request.json
        db.roles.insert_one(data)
        return jsonify({"msg": "Role added"}), 201
    elif request.method == 'DELETE':
        role = request.args.get('role')
        db.roles.delete_one({'role': role})
        return jsonify({"msg": "Role deleted"})
@admin_bp.route('/assign-role', methods=['POST'])
@jwt_required()
@role_required(['Admin'])
def assign_role():
    db = current_app.db
    data = request.json
    db.users.update_one({'email': data['email']}, {'$set': {'role': data['role']}})
    return jsonify({"msg": "Role assigned"})

