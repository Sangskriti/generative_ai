from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv
from pymongo import MongoClient
import os

def create_app():
    load_dotenv()
    app = Flask(__name__)
    CORS(app)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET')

    jwt = JWTManager(app)

    client = MongoClient(os.getenv("MONGO_URI"))
    app.db = client.get_default_database()

    from app.auth.routes import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.website import website_bp
    from app.routes.preview import preview_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(website_bp, url_prefix='/website')
    app.register_blueprint(preview_bp, url_prefix='/preview')

    with app.app_context():
        print("\n✅ Registered routes:")
        for rule in app.url_map.iter_rules():
            print(f"{rule.endpoint:30s} {list(rule.methods)} -> {rule}")

    return app
