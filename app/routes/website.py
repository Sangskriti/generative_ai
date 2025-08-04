from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId, errors as bson_errors
from app.utils.access_control import role_required
from app.services.ai_generator import generate_website_content
from openai.error import OpenAIError

website_bp = Blueprint('website', __name__)

def convert_objectid_to_str(document):
    if isinstance(document, dict):
        document['_id'] = str(document['_id'])
        if 'owner' in document and isinstance(document['owner'], ObjectId):
            document['owner'] = str(document['owner'])
    return document


@website_bp.route('/', methods=['POST'])
@jwt_required()
@role_required(['Admin', 'Editor', 'Viewer'])
def create_website():
    try:
        db = current_app.db
        data = request.get_json()

       
        if not data or 'business_type' not in data or 'industry' not in data:
            return jsonify({"msg": "Missing business_type or industry"}), 400

        
        try:
            content = generate_website_content(data['business_type'], data['industry'])
        except OpenAIError as e:
            return jsonify({"error": "AI generation failed", "details": str(e)}), 500
        
        content["business_type"] = data["business_type"]
        content["industry"] = data["industry"]

        user_id = get_jwt_identity()
        content.update({"owner": ObjectId(user_id)})
        result = db.websites.insert_one(content)
        return jsonify({"id": str(result.inserted_id)}), 201

    except Exception as e:
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500




@website_bp.route('/<string:id>', methods=['GET'])
@jwt_required()
@role_required(['Admin', 'Editor', 'Viewer'])
def get_website(id):
    try:
        db = current_app.db
        website = db.websites.find_one({"_id": ObjectId(id)})

        if not website:
            return jsonify({"msg": "Website not found"}), 404

        cleaned_website = convert_objectid_to_str(website)
        return jsonify(cleaned_website), 200

    except bson_errors.InvalidId:
        return jsonify({"msg": "Invalid ID format"}), 400
    except Exception as e:
        return jsonify({"msg": "Internal Server Error", "details": str(e)}), 500



@website_bp.route('/<string:id>', methods=['PUT'])
@jwt_required()
@role_required(['Admin', 'Editor', 'Viewer'])
def update_website(id):
    try:
        db = current_app.db
        data = request.get_json()

        result = db.websites.update_one({"_id": ObjectId(id)}, {"$set": data})

        if result.matched_count == 0:
            return jsonify({"msg": "Website not found"}), 404

        return jsonify({"msg": "Website updated successfully"}), 200

    except bson_errors.InvalidId:
        return jsonify({"msg": "Invalid ID format"}), 400

    except Exception as e:
        return jsonify({"msg": "Internal Server Error", "details": str(e)}), 500
    



@website_bp.route('/<string:id>', methods=['DELETE'])
@jwt_required()
@role_required(['Admin'])  # Restrict delete to Admins only
def delete_website(id):
    try:
        db = current_app.db
        result = db.websites.delete_one({"_id": ObjectId(id)})

        if result.deleted_count == 0:
            return jsonify({"msg": "Website not found"}), 404

        return jsonify({"msg": "Website deleted successfully"}), 200

    except bson_errors.InvalidId:
        return jsonify({"msg": "Invalid ID format"}), 400

    except Exception as e:
        return jsonify({"msg": "Internal Server Error", "details": str(e)}), 500
