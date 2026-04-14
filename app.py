from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import close_db

# Register blueprints (routes)
from routes.auth import auth_bp
from routes.languages import languages_bp
from routes.progress import progress_bp
from routes.certifications import certifications_bp
from routes.projects import projects_bp
from routes.challenges import challenges_bp
from routes.ai import ai_bp

from flask_mail import Mail

# Create Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize Mail
mail = Mail(app)

# Enable CORS for local dev and mobile access - open wildcard
CORS(app, resources={r"/*": {"origins": "*"}})

# Register teardown function to close DB connection
app.teardown_appcontext(close_db)

# Basic health check route
@app.route('/')
def index():
    return jsonify({'status': 'online', 'message': 'ProgramA-Z API Running'})

# Basic health check route

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(languages_bp, url_prefix='/api/languages')
app.register_blueprint(progress_bp, url_prefix='/api/progress')
app.register_blueprint(certifications_bp, url_prefix='/api/certifications')
app.register_blueprint(projects_bp, url_prefix='/api/projects')
app.register_blueprint(challenges_bp, url_prefix='/api/challenges')
app.register_blueprint(ai_bp, url_prefix='/api/ai')

if __name__ == '__main__':
    print("Server starting at http://127.0.0.1:5000")
    print(f"Ensure Database is initialized at {Config.DATABASE}")
    app.run(host='127.0.0.1', port=5000)
