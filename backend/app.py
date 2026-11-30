import os
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_migrate import Migrate
from werkzeug.security import check_password_hash, generate_password_hash
from config import config_by_name
from models import User, Meal, db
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
        if session.get('role') == 'admin':
            return redirect(url_for('menu'))
        return redirect(url_for('catalog'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user:
            if check_password_hash(user.password_hash, password):
                session['user_id'] = user.id
                session['username'] = user.username
                session['role'] = user.role.value
                print(user.role)

                if user.role == 'admin':
                    return redirect(url_for('menu'))

                return redirect(url_for('catalog'))
            flash('Invalid username or password.', 'error')
        else:
            flash('Invalid username or password.', 'error')
    return render_template('/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password') or ''
            email = request.form.get('email')
            name = request.form.get('name')
            role = request.form.get('role', 'customer')

            if User.query.filter_by(username=username).first():
                flash('Username already exists.', 'error')
                return redirect(url_for('login'))

            new_user = User()
            new_user.username=username
            new_user.password_hash=generate_password_hash(password)
            new_user.role=role
            new_user.email=email
            new_user.name=name

            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            print(f"Error during registration: {e}")
            db.session.rollback()
            flash('Cannot register user.', 'error')
    return render_template('/registration.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/catalog')
@role_required('customer', 'admin')
def catalog():

    return render_template(
        '/customer/catalog.html'
    )
    
@app.route('/menu', methods=['GET', 'POST'])
@role_required('admin')
def menu():
    if request.method == "POST":
        try:
            name = request.form.get('name')
            price = request.form.get('price')
            category = request.form.get('category')
            description = request.form.get('description', '')
            # img_url = request.form.get('image', '')

            if Meal.query.filter_by(name=name).first():
                flash('Meal already exist.', 'error')
                return redirect(url_for('menu'))

            new_meal = Meal()
            new_meal.name = name
            new_meal.price = price
            new_meal.category = category
            new_meal.description = description

            db.session.add(new_meal)
            db.session.commit()
            flash('Meal added successfully.', 'success')
            return redirect(url_for('menu'))
        except Exception as e:
            print(f"Error adding meal: {e}")
            db.session.rollback()
            flash('cannot add new meal.', 'error')

    return render_template(
        'admin/menu.html'
    )


if __name__ == '__main__':
    app.run(port=5000)