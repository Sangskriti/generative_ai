from flask import Blueprint, render_template, current_app
from bson import ObjectId

preview_bp = Blueprint('preview', __name__)

@preview_bp.route('/<id>', methods=['GET'])
def preview_site(id):
    db = current_app.db
    data = db.websites.find_one({"_id": ObjectId(id)})
    if not data:
        return "Not Found", 404
    return render_template("index.html", content=data)