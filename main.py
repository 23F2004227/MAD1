from flask import Flask, render_template
from controller.database import db
from controller.config import Config
from controller.models import User, Trek, Booking, StaffProfile
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)
app.config['UPLOAD_FOLDER'] = os.path.join(
    'static',
    'uploads',
    'treks'
)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db.init_app(app)

print('Using DB URI:', app.config['SQLALCHEMY_DATABASE_URI'])

with app.app_context():
    db.create_all()

    admin_user = User.query.filter_by(role='admin').first()
    if not admin_user:
        admin_user = User(
            user_email='admin@gmail.com',
            password='admin123',
            user_name='Admin',
            role='admin',
            is_approved=True
        )
        db.session.add(admin_user)
        db.session.commit()





from controller.auth_routes import *
from controller.routes import *


if __name__ == '__main__':
    app.run() 