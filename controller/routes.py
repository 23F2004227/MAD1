from main import app
from flask import flash, redirect, render_template, request, session
from controller.models import *
from controller.database import db
import os
from werkzeug.utils import secure_filename
from datetime import datetime


@app.route('/')
def home():
    treks = []
    if session.get('role') == 'user':
        treks = Trek.query.filter_by(status='Active').all()
    return render_template('home.html', treks=treks)



@app.route('/add_category', methods=['GET', 'POST'])
def add_category():


    # only admin can access

    if session.get('role') != 'admin':

        return redirect('/')



    if request.method == 'GET':

        return render_template('add_category.html')



    if request.method == 'POST':


        category_name = request.form.get('category_name')
        description = request.form.get('description')

        # validation

        if not category_name or not description:

            flash('Please fill all fields')
            return render_template('add_category.html')

        # check duplicate category

        existing_category = TrekCategory.query.filter_by(
            category_name=category_name
        ).first()

        if existing_category:

            flash('Category already exists')
            return render_template('add_category.html')


        # create category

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

    # only admin access
    if session.get('role') != 'admin':
        return redirect('/')

    # get all categories
    categories = TrekCategory.query.all()

    # get all treks
    treks = Trek.query.all()

    # get pending staff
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

    treks = Trek.query.filter_by(status='Active').all()
    return render_template('user_dashboard.html',treks=treks)

@app.route('/book_trek/<int:trek_id>')
def book_trek(trek_id):


    if session.get('role') != 'user':

        return redirect('/')



    user = User.query.filter_by(
        user_email=session.get('user_email')
    ).first()



    trek = Trek.query.get(trek_id)



    if not trek:

        flash("Trek not found")

        return redirect('/')



    existing_booking = Booking.query.filter_by(
        trek_id=trek_id,
        user_id=user.user_id
    ).first()



    if existing_booking:

        flash("You have already booked this trek")

        return redirect('/')



    if trek.available_slots <= 0:

        flash("No slots available")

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


    return redirect('/')

@app.route('/approve_staff/<int:user_id>')
def approve_staff(user_id):

    if session.get('role') != 'admin':
        return redirect('/')

    staff = User.query.get(user_id)

    if staff:

        staff.is_approved = True
        db.session.commit()

        flash("Staff approved successfully")

    return redirect('/admin_dashboard')

@app.route('/add_trek', methods=['GET','POST'])
def add_trek():


    # only admin can access

    if session.get('role') != 'admin':
        return redirect('/')

    categories = TrekCategory.query.all()

    if request.method == 'GET':

        return render_template(
            'add_trek.html',
            categories=categories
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

        # get uploaded PDF
        trek_file = request.files.get('trek_file')

        filename = None

        # save PDF file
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

                return render_template('add_trek.html',categories=categories)

        # create trek object

        new_trek = Trek(

            trek_name=trek_name,
            category_id=category_id,
            difficulty=difficulty,
            duration=duration,
            trek_location=trek_location,
            available_slots=available_slots,
            trek_price=trek_price,
            status=status,
            trek_document=filename,
            assigned_staff=1

        )

        db.session.add(new_trek)
        db.session.commit()

        flash("Trek added successfully")
        return redirect('/admin_dashboard')

@app.route('/admin_bookings')
def admin_bookings():

    if session.get('role') != 'admin':

        return redirect('/')

    # Only show pending bookings awaiting approval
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
        flash("Booking approved successfully")


    else:

        flash("Booking not found")


    return redirect('/admin_bookings')



@app.route('/reject_booking/<int:booking_id>')
def reject_booking(booking_id):

    if session.get('role') != 'admin':
        return redirect('/')


    booking = Booking.query.get(booking_id)


    if booking:

        booking.booking_status = "Rejected"

        db.session.commit()

        flash("Booking rejected")


    else:

        flash("Booking not found")


    return redirect('/admin_bookings')

@app.route('/admin_summary')
def admin_summary():

    if session.get('role') != 'admin':
        return redirect('/')

    categories = TrekCategory.query.all()

    category_data = []
    category_labels = []
    category_counts = []

    for category in categories:
        count = len(category.treks)
        category_data.append({
            "name": category.category_name,
            "count": count
        })
        category_labels.append(category.category_name)
        category_counts.append(count)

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
        category_data=category_data,
        booking_status=booking_status,
        category_labels=category_labels,
        category_counts=category_counts,
        booking_labels=booking_labels,
        booking_counts=booking_counts,
        trek_labels=trek_labels,
        trek_counts=trek_counts
    )