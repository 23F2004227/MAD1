from main import app
from flask import flash, redirect, render_template, request, session
from controller.models import User
from controller.database import db


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'GET':
        # check if user is already logged in
        if "user_email" in session:
            return redirect('/')

        return render_template('login.html')


    if request.method == 'POST':

        email = request.form.get('email', None)
        password = request.form.get('password', None)


        # validate email and password
        if not email or not password:
            flash('Please provide both email and password')
            return render_template('login.html')


        if '@' not in email:
            flash('Please provide a valid email address')
            return render_template('login.html')


        # Query database to check if user exists
        user = User.query.filter_by(user_email=email).first()


        if not user:
            flash('User does not exist. Please register first.')
            return render_template('login.html')


        # Check password
        if user.password != password:
            flash('Incorrect password. Check your password and try again.')
            return render_template('login.html')


        # Check staff approval
        if user.role == 'staff' and user.is_approved == False:
            flash('Your account is not approved yet. Please wait for approval.')
            return render_template('login.html')


        # Create session
        session["user_email"] = user.user_email
        session["role"] = user.role


        # Redirect to home page after login
        flash('User logged in successfully!')
        return redirect('/')
    
@app.route('/logout')
def logout():

    # remove logged-in user information
    if "user_email" in session:
        session.pop("user_email")

    if "role" in session:
        session.pop("role")

    flash('User logged out successfully!')

    return redirect("/login")

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'GET':
        return render_template('register.html')

    if request.method == 'POST':

        email = request.form.get('email', None)
        password = request.form.get('password', None)
        confirm_password = request.form.get('confirm_password', None)
        name = request.form.get('user_name', None)

        role = request.form.get('role', None)


        # validate email and password
        if not email or not password or not confirm_password or not name or not role:
            flash('All fields are required. Please fill in all the details.')
            return render_template('register.html')


        if '@' not in email:
            flash('Please provide a valid email address')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match')
            return render_template('register.html')
        
        if len(password) < 8:
            flash('Password must be at least 8 characters long')
            return render_template('register.html')


        # Check if user already exists
        existing_user = User.query.filter_by(user_email=email).first()
        if existing_user:
            flash('User already exists. Please login.')
            return render_template('register.html')


        # Create new user
        new_user = User(
            user_email=email,
            password=password,
            user_name=name,
            role=role,
            is_approved=True if role == 'user' else False  
        )


        db.session.add(new_user)
        db.session.commit()


        if role == "staff":
            flash("Staff registration successful. Please wait for admin approval.")
        else:
            flash("User registration successful. Please login.")

        return redirect('/login')