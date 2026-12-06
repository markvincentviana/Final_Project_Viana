from flask import Flask, render_template, redirect, url_for, flash, abort
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from dotenv import load_dotenv
import os

# Load config
load_dotenv()
app = Flask(__name__)

# Configuration — use environment variable or placeholder
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

from models import db, User
from forms import RegistrationForm, LoginForm

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Please sign in to access the research dashboard."

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables (first run)
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def home():
    return render_template('home.html', title="Home")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please sign in.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html', title="Sign Up", form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html', title="Sign In", form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return render_template('logout.html', title="Sign Out")

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', title="Research Dashboard")

@app.route('/dataset')
@login_required
def dataset():
    return render_template('dataset.html', title="Dataset Explorer")

@app.route('/about')
def about():
    return render_template('about.html', title="Methodology")

if __name__ == '__main__':
  app.run(debug=True, host='0.0.0.0', port=8080)