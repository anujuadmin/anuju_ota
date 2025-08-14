import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from src.models.user import db, User
import uuid
from src.models.booking import Booking, Flight, Passenger, Hotel, Payment, Notification
from src.routes.user import user_bp
from src.routes.flights import flights_bp
from src.routes.hotels import hotels_bp
from src.routes.payments import payments_bp
from src.routes.auth import auth_bp
from src.routes.admin import admin_bp

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'asdf#FGSgvasgf$5$WGT')

# Enable CORS for all routes
CORS(app)

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api/users')
app.register_blueprint(flights_bp, url_prefix='/api/flights')
app.register_blueprint(hotels_bp, url_prefix='/api/hotels')
app.register_blueprint(payments_bp, url_prefix='/api/payments')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(admin_bp, url_prefix='/api/admin')

# uncomment if you need to use database
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
with app.app_context():
    db.create_all()
    # Create a default admin user if no users exist
    if User.query.count() == 0:
        from src.services.auth_service import AuthService
        auth_service = AuthService()
        admin_user = User(
            user_id=str(uuid.uuid4()),
            email="admin@anuju.com",
            password_hash=auth_service.hash_password("AdminPass123!"),
            first_name="Site",
            last_name="Admin",
            role="admin",
            is_admin=True,
            is_verified=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin user created: admin@anuju.com")

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
