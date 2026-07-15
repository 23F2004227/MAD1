from main import app
from flask import flash, redirect, render_template, request, session
from controller.models import *
from controller.database import db
import os
from werkzeug.utils import secure_filename
from datetime import datetime


@app.route('/')
def home():
    if session.get('role') == 'admin':
        return redirect('/admin_dashboard')
    if session.get('role') == 'staff':
        return redirect('/staff_dashboard')
    if session.get('role') == 'user':
        return redirect('/user_dashboard')

    return render_template('home.html')



@app.route('/add_category', methods=['GET', 'POST'])
def add_category():


    if session.get('role') != 'admin':

        return redirect('/')



    if request.method == 'GET':

        return render_template('add_category.html')



    if request.method == 'POST':


        category_name = request.form.get('category_name')
        description = request.form.get('description')

        if not category_name or not description:

            flash('Please fill all fields')
            return render_template('add_category.html')

        existing_category = TrekCategory.query.filter_by(
            category_name=category_name
        ).first()

        if existing_category:

            flash('Category already exists')
            return render_template('add_category.html')


        new_category = TrekCategory(

            category_name=category_name,
            description=description

        )

        db.session.add(new_category)
        db.session.commit()

        flash('Category added successfully')
        return redirect('/admin_dashboard')
    

@app.route('/admin_dashboard')
def admin_dashboard():

    if session.get('role') != 'admin':
        return redirect('/')

    categories = TrekCategory.query.all()

    treks = Trek.query.all()

    pending_staff = User.query.filter_by(
        role='staff',
        is_approved=False
    ).all()

    return render_template(
        'admin_dashboard.html',
        categories=categories,
        treks=treks,
        pending_staff=pending_staff
    )

@app.route('/user_dashboard')
def user_dashboard():

    if session.get('role') != 'user':
        return redirect('/')

    user = User.query.filter_by(user_email=session.get('user_email')).first()
    treks = Trek.query.filter_by(status='Active').all()
    booked_trek_ids = []

    if user:
        booked_trek_ids = [
            booking.trek_id
            for booking in Booking.query.filter(
                Booking.user_id == user.user_id,
                Booking.booking_status.in_(['Pending', 'Accepted'])
            ).all()
        ]

    return render_template('user_dashboard.html', treks=treks, booked_trek_ids=booked_trek_ids)


@app.route('/staff_dashboard')
def staff_dashboard():

    if session.get('role') != 'staff':
        return redirect('/')

    user = User.query.filter_by(user_email=session.get('user_email')).first()

    if not user or not user.is_approved:
        flash('Unauthorized access.', 'danger')
        return redirect('/login')

    assigned_treks = Trek.query.filter_by(assigned_staff=user.user_id).all()
    assigned_trek_ids = [trek.trek_id for trek in assigned_treks]

    bookings = []
    if assigned_trek_ids:
        bookings = Booking.query.filter(Booking.trek_id.in_(assigned_trek_ids)).order_by(Booking.booking_date.desc()).all()

    return render_template(
        'staff_dashboard.html',
        staff_email=user.user_email,
        assigned_treks=assigned_treks,
        bookings=bookings
    )


@app.route('/my_bookings')
def my_bookings():

    if session.get('role') != 'user':
        return redirect('/')

    user = User.query.filter_by(user_email=session.get('user_email')).first()

    if not user:
        return redirect('/')

    bookings = Booking.query.filter_by(user_id=user.user_id).order_by(Booking.booking_date.desc()).all()

    return render_template('my_bookings.html', bookings=bookings)


@app.route('/book_trek/<int:trek_id>')
def book_trek(trek_id):


    if session.get('role') != 'user':

        return redirect('/')



    user = User.query.filter_by(
        user_email=session.get('user_email')
    ).first()



    trek = Trek.query.get(trek_id)



    if not trek:

        flash("Trek not found", "danger")

        return redirect('/')



    existing_booking = Booking.query.filter_by(
        trek_id=trek_id,
        user_id=user.user_id
    ).filter(
        Booking.booking_status.in_(['Pending', 'Accepted'])
    ).first()



    if existing_booking:

        flash("Already booked this trek", "warning")

        return redirect('/')



    if trek.available_slots <= 0:

        flash("Slots full", "danger")

        return redirect('/')



    booking = Booking(

        trek_id=trek.trek_id,

        user_id=user.user_id,

        booking_date=datetime.now(),

        booking_status="Pending",

        payment_status="Pending"

    )


    trek.available_slots -= 1


    db.session.add(booking)

    db.session.commit()



    flash("Trek booked successfully")


    return redirect('/user_dashboard')

@app.route('/approve_staff/<int:user_id>')
def approve_staff(user_id):

    if session.get('role') != 'admin':
        return redirect('/')

    staff = User.query.get(user_id)

    if staff:

        staff.is_approved = True
        db.session.commit()

        flash("Staff approved successfully", "success")

    return redirect('/admin_dashboard')

@app.route('/reject_staff/<int:user_id>')
def reject_staff(user_id):

    if session.get('role') != 'admin':
        return redirect('/')

    staff = User.query.get(user_id)

    if staff and staff.role == 'staff' and not staff.is_approved:
        db.session.delete(staff)
        db.session.commit()
        flash("Staff request rejected", "warning")

    return redirect('/admin_dashboard')

@app.route('/add_trek', methods=['GET','POST'])
def add_trek():


    # only admin can access

    if session.get('role') != 'admin':
        return redirect('/')

    categories = TrekCategory.query.all()
    approved_staff = User.query.filter_by(role='staff', is_approved=True).all()

    name_counts = {}
    for staff in approved_staff:
        name_counts[staff.user_name] = name_counts.get(staff.user_name, 0) + 1

    for staff in approved_staff:
        if name_counts.get(staff.user_name, 0) > 1:
            staff.display_name = f"{staff.user_name} ({staff.user_email})"
        else:
            staff.display_name = staff.user_name

    if request.method == 'GET':

        return render_template(
            'add_trek.html',
            categories=categories,
            approved_staff=approved_staff
        )


    if request.method == 'POST':

        trek_name = request.form.get('trek_name')
        category_id = request.form.get('category_id')
        difficulty = request.form.get('difficulty')
        duration = request.form.get('duration')
        trek_location = request.form.get('trek_location')
        available_slots = request.form.get('available_slots')
        trek_price = request.form.get('trek_price')
        status = request.form.get('status')
        assigned_staff = request.form.get('assigned_staff')

        trek_file = request.files.get('trek_file')

        filename = None

        if trek_file and trek_file.filename != "":


            if trek_file.filename.lower().endswith('.pdf'):


                filename = secure_filename(
                    trek_file.filename
                )


                trek_file.save(
                    os.path.join(
                        app.config['UPLOAD_FOLDER'],
                        filename
                    )
                )


            else:

                flash("Only PDF files are allowed")

                return render_template('add_trek.html', categories=categories, approved_staff=approved_staff)

        if not assigned_staff:
            flash('Please select an approved staff member to assign this trek', 'warning')
            return render_template('add_trek.html', categories=categories, approved_staff=approved_staff)

        try:
            assigned_staff_id = int(assigned_staff)
        except Exception:
            flash('Invalid staff selection', 'warning')
            return render_template('add_trek.html', categories=categories, approved_staff=approved_staff)

        staff_user = User.query.get(assigned_staff_id)
        if not staff_user or staff_user.role != 'staff' or not staff_user.is_approved:
            flash('Selected user is not an approved staff member', 'warning')
            return render_template('add_trek.html', categories=categories, approved_staff=approved_staff)

        try:
            duration_val = int(duration) if duration is not None and duration != '' else 0
        except Exception:
            duration_val = 0

        try:
            available_slots_val = int(available_slots) if available_slots is not None and available_slots != '' else 0
        except Exception:
            available_slots_val = 0

        try:
            trek_price_val = float(trek_price) if trek_price is not None and trek_price != '' else 0.0
        except Exception:
            trek_price_val = 0.0

        new_trek = Trek(
            trek_name=trek_name,
            category_id=category_id,
            difficulty=difficulty,
            duration=duration_val,
            trek_location=trek_location,
            available_slots=available_slots_val,
            trek_price=trek_price_val,
            status=status,
            trek_document=filename,
            assigned_staff=assigned_staff_id
        )

        db.session.add(new_trek)
        db.session.commit()

        flash("Trek added successfully", 'success')
        return redirect('/admin_dashboard')

@app.route('/admin_bookings')
def admin_bookings():

    if session.get('role') != 'admin':

        return redirect('/')

    bookings = Booking.query.filter_by(booking_status='Pending').all()

    return render_template(
        'admin_bookings.html',
        bookings=bookings
    )

@app.route('/approve_booking/<int:booking_id>')
def approve_booking(booking_id):

    if session.get('role') != 'admin':
        return redirect('/')


    booking = Booking.query.get(booking_id)


    if booking:

        booking.booking_status = "Accepted"
        db.session.commit()
        flash("Booking approved successfully", "success")


    else:

        flash("Booking not found", "danger")


    return redirect('/admin_bookings')



@app.route('/reject_booking/<int:booking_id>')
def reject_booking(booking_id):

    if session.get('role') != 'admin':
        return redirect('/')


    booking = Booking.query.get(booking_id)


    if booking:

        booking.booking_status = "Rejected"

        db.session.commit()

        flash("Booking rejected", "warning")


    else:

        flash("Booking not found", "danger")


    return redirect('/admin_bookings')


@app.route('/staff_accept_booking/<int:booking_id>')
def staff_accept_booking(booking_id):

    if session.get('role') != 'staff':
        return redirect('/')

    user = User.query.filter_by(user_email=session.get('user_email')).first()
    booking = Booking.query.get(booking_id)

    if not user or not booking or booking.booking_status != 'Pending':
        flash('Invalid action.', 'warning')
        return redirect('/staff_dashboard')

    trek = Trek.query.get(booking.trek_id)
    if not trek or trek.assigned_staff != user.user_id:
        flash('Invalid action.', 'danger')
        return redirect('/staff_dashboard')

    booking.booking_status = 'Accepted'
    db.session.commit()
    flash('Booking accepted.', 'success')
    return redirect('/staff_dashboard')


@app.route('/staff_reject_booking/<int:booking_id>')
def staff_reject_booking(booking_id):

    if session.get('role') != 'staff':
        return redirect('/')

    user = User.query.filter_by(user_email=session.get('user_email')).first()
    booking = Booking.query.get(booking_id)

    if not user or not booking or booking.booking_status != 'Pending':
        flash('Invalid action.', 'warning')
        return redirect('/staff_dashboard')

    trek = Trek.query.get(booking.trek_id)
    if not trek or trek.assigned_staff != user.user_id:
        flash('Invalid action.', 'danger')
        return redirect('/staff_dashboard')

    booking.booking_status = 'Rejected'
    trek.available_slots = (trek.available_slots or 0) + 1
    db.session.commit()
    flash('Booking rejected.', 'warning')
    return redirect('/staff_dashboard')


@app.route('/admin_summary')
def admin_summary():

    if session.get('role') != 'admin':
        return redirect('/')


    categories = TrekCategory.query.all()


    category_labels = []
    category_counts = []


    for category in categories:

        category_labels.append(category.category_name)

        category_counts.append(len(category.treks))



    bookings = Booking.query.all()


    booking_status = {
        "Pending": 0,
        "Accepted": 0,
        "Rejected": 0
    }


    for booking in bookings:

        if booking.booking_status in booking_status:

            booking_status[booking.booking_status] += 1



    booking_labels = list(booking_status.keys())

    booking_counts = list(booking_status.values())




    treks = Trek.query.all()


    trek_labels = []

    trek_counts = []


    for trek in treks:

        trek_labels.append(trek.trek_name)

        trek_counts.append(len(trek.bookings))





    return render_template(
        'admin_summary.html',

        category_labels=category_labels,

        category_counts=category_counts,

        booking_labels=booking_labels,

        booking_counts=booking_counts,

        trek_labels=trek_labels,

        trek_counts=trek_counts
    )