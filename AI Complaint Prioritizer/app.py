
import os
from datetime import datetime

from flask import Flask, render_template, send_from_directory

from config import Config
from database.seed_data import seed_database
from routes import (
    citizen_bp,
    department_bp,
    community_bp,
    api_bp
)


def create_app():
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Create writable directories
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    database_directory = os.path.dirname(Config.DATABASE_PATH)
    if database_directory:
        os.makedirs(database_directory, exist_ok=True)

    # Initialize and seed database
    seed_database()

    # Register Blueprints
    app.register_blueprint(citizen_bp)
    app.register_blueprint(department_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(api_bp)

    # Custom Template Filters
    @app.template_filter('datetime_format')
    def datetime_format(value, format='%d %b %Y, %I:%M %p'):
        if not value:
            return "N/A"

        try:
            if isinstance(value, str):
                dt = datetime.strptime(
                    value[:19],
                    '%Y-%m-%d %H:%M:%S'
                )
            else:
                dt = value

            return dt.strftime(format)

        except Exception:
            return str(value)

    @app.template_filter('priority_badge')
    def priority_badge(priority):
        mapping = {
            'Critical': 'badge-critical',
            'High': 'badge-high',
            'Medium': 'badge-medium',
            'Low': 'badge-low'
        }

        return mapping.get(priority, 'badge-neutral')

    @app.template_filter('status_badge')
    def status_badge(status):
        mapping = {
            'Submitted': 'badge-info',
            'AI Analyzed': 'badge-purple',
            'Department Assigned': 'badge-indigo',
            'Accepted': 'badge-warning',
            'In Progress': 'badge-amber',
            'Resolved': 'badge-success',
            'Citizen Confirmed': 'badge-emerald'
        }

        return mapping.get(status, 'badge-neutral')

    # Uploaded file route
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(
            Config.UPLOAD_FOLDER,
            filename
        )

    # 404 Error Handler
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template(
            'base.html',
            not_found=True
        ), 404

    return app


# Vercel Flask entry point
app = create_app()


# Local development
if __name__ == '__main__':
    print("==============================================================")
    print(" AI Complaint Prioritizer")
    print(" Running on http://127.0.0.1:5000")
    print(" Citizen Portal: http://127.0.0.1:5000/")
    print(" Department Dashboard: http://127.0.0.1:5000/department/dashboard")
    print(" Track Complaints: http://127.0.0.1:5000/track")
    print("==============================================================")

    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True
    )
