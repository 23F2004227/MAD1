from controller.database import db

class User(db.Model):
    __tablename__ = 'user'
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_email=db.Column(db.String(50), unique=True, nullable=False)
    password=db.Column(db.String(250), nullable=False)
    user_name=db.Column(db.String(50), nullable=False)
    role=db.Column(db.String(20), nullable=False)
    is_approved=db.Column(db.Boolean, default=False)

    bookings = db.relationship('Booking', backref='user', lazy=True)
    managed_treks = db.relationship('Trek', backref='staff', lazy=True)
    staff_profile = db.relationship('StaffProfile', backref='user', uselist=False)

class Trek(db.Model):
    __tablename__ = 'trek'

    trek_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_id = db.Column(db.Integer, db.ForeignKey('trek_category.category_id'), nullable=False)
    trek_name=db.Column(db.String(50), nullable=False)
    difficulty=db.Column(db.String(20), nullable=False)
    duration=db.Column(db.Integer, nullable=False)
    trek_location=db.Column(db.String(50), nullable=False)
    available_slots=db.Column(db.Integer, nullable=False)
    trek_price=db.Column(db.Float, nullable=False)
    status=db.Column(db.String(20), nullable=False)
    assigned_staff=db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    trek_document=db.Column(db.String(200), nullable=True)

    bookings = db.relationship('Booking', backref='trek', lazy=True)
    
class Booking(db.Model):
    __tablename__ = 'booking'

    booking_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    trek_id=db.Column(db.Integer, db.ForeignKey('trek.trek_id'), nullable=False)
    user_id=db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    booking_date=db.Column(db.DateTime, nullable=False)
    booking_status=db.Column(db.String(20), nullable=False)
    payment_status=db.Column(db.String(20), nullable=False)

class StaffProfile(db.Model):
    __tablename__ = 'staff_profile'

    staff_profile_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id=db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    staff_name=db.Column(db.String(50), nullable=False)
    staff_email=db.Column(db.String(50), unique=True, nullable=False)
    staff_experience=db.Column(db.String(100), nullable=False)
    staff_specialization=db.Column(db.String(100), nullable=False)
    staff_phone=db.Column(db.String(15), nullable=False)
    staff_address=db.Column(db.String(100), nullable=False)
    
class TrekCategory(db.Model):
    __tablename__ = 'trek_category'

    category_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    category_name = db.Column(db.String(50),unique=True,nullable=False)
    description = db.Column(db.String(200), nullable=False)

# one category can have many treks
    treks = db.relationship('Trek',backref='category',lazy=True)

class CategoryDocument(db.Model):

    __tablename__ = 'category_document'

    document_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    category_id = db.Column(db.Integer,db.ForeignKey('trek_category.category_id'),nullable=False)
    document_name = db.Column(db.String(100),nullable=False)
    document_path = db.Column(db.String(200),nullable=False)
    category = db.relationship('TrekCategory',backref='documents')

