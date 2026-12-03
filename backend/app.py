import os
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_migrate import Migrate
from werkzeug.security import check_password_hash, generate_password_hash
from models import User, Meal, Order, Review, db
from config import config_by_name
from decorator import role_required
 
migrate = Migrate()
 
 
def create_app(config_name='dev'):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.init_app(app)
    migrate.init_app(app, db)
    return app
 
 
app = create_app(os.environ.get('.env', 'dev'))
 
 
@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'ADMIN':
            return redirect(url_for('menu'))
        return redirect(url_for('catalog'))
    return redirect(url_for('login'))
 
 
@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id'):
        if session.get('role') == 'admin':
            return redirect(url_for('menu'))
        return redirect(url_for('catalog'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
 
        user = User.query.filter_by(username=username).first()
        if user:
            if check_password_hash(user.password_hash, password):
                session['user_id'] = user.id
                session['username'] = user.username
                session['role'] = user.role
                print(user.role)
 
                if user.role == 'admin':
                    return redirect(url_for('menu'))
 
                return redirect(url_for('catalog'))
        flash('Invalid username or password.', 'error')
    return render_template('/login.html')
 
 
@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_id'):
            if session.get('role') == 'admin':
                return redirect(url_for('menu'))
            return redirect(url_for('catalog'))
        
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password', '')
            email = request.form.get('email')
            name = request.form.get('name')
            role = request.form.get('role', 'customer')
 
            if User.query.filter_by(username=username).first():
                flash('Username already exists.', 'error')
                return redirect(url_for('register'))
 
            new_user = User()
            new_user.username = username
            new_user.password_hash = generate_password_hash(password)
            new_user.role = role
            new_user.email = email
            new_user.name = name
 
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))
 
        except Exception as e:
            print(f"Error during registration: {e}")
            db.session.rollback()
            flash('Cannot register user.', 'error')
    return render_template('/register.html')
 
 
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
 
 
@app.route('/catalog')
@role_required('Customer', 'Admin')
def catalog():
    meals = Meal.query.all()
 
    return render_template(
        'customer/catalog.html',
        meals = meals,
    )
 
 
@app.route('/menu', methods=['GET', 'POST'])
@role_required('Admin')
def menu():
    meals = Meal.query.all()
    orders = Order.query.all()
    customers = User.query.filter_by(role='customer').all()
    revenues = db.session.query(db.func.sum(Order.total_price)).scalar() or 0
    order_pending = Order.query.filter_by(status='Pending').count()
    order_completed = Order.query.filter_by(status='Completed').count()
 
    if request.method == "POST":
        try:
            name = request.form.get('name')
            price = request.form.get('price')
            category = request.form.get('category')
            description = request.form.get('description', '')
            is_available = "available" in request.form
            # img_url = request.form.get('image', '')
 
            if Meal.query.filter_by(name=name).first():
                flash('Meal already exists.', 'error')
                return redirect(url_for('menu'))
 
            new_meal = Meal()
            new_meal.name = name
            new_meal.price = price
            new_meal.category = category
            new_meal.description = description
            new_meal.available = is_available
 
            db.session.add(new_meal)
            db.session.commit()
            flash('Meal added successfully.', 'success')
            return redirect(url_for('menu'))   
 
        except Exception as e:
            print(f"Error adding meal: {e}")
            db.session.rollback()
            flash('Cannot add new meal.', 'error')
 
    return render_template(
        'admin/menu.html', 
        meals=meals,
        orders = orders,
        customers = customers,
        revenues = revenues,
        order_pending = order_pending,
        order_completed = order_completed
    )
 
if __name__ == '__main__':
    app.run(port=5000)