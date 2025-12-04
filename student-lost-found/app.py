from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# ------------------- CONFIG -------------------
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'users.db')
upload_folder = os.path.join(basedir, 'static/uploads')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = upload_folder

db = SQLAlchemy(app)

# ------------------- MODELS -------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(20), nullable=False)
    item_type = db.Column(db.String(10), nullable=False)
    student_id = db.Column(db.String(20), nullable=False)
    image_filename = db.Column(db.String(200), nullable=True)


# ------------------- ROUTES -------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please login.')
            return redirect(url_for('login'))

        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registered successfully. Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Try again.')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('You have been logged out.')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/report_item', methods=['GET', 'POST'])
def report_item():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        student_name = request.form['student_name']   # fixed
        category = request.form['category']
        description = request.form['description']
        date = request.form['date']
        item_type = request.form['item_type']
        student_id = request.form['student_id']
        image = request.files.get('image')   # safer than ['image']


        image_filename = None
        if image and image.filename != '':
            filename = secure_filename(image.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image.save(image_path)
            image_filename = filename

        new_item = Item(
            student_name=student_name,
            category=category,
            description=description,
            date=date,
            item_type=item_type,
            student_id=student_id,
            image_filename=image_filename
        )
        db.session.add(new_item)
        db.session.commit()

        flash('Item reported successfully!', 'success')
        return redirect(url_for('report_item'))

    return render_template('report_item.html')


@app.route('/view_items')
def view_items():
    if 'username' not in session:
        return redirect(url_for('login'))

    items = Item.query.all()
    return render_template('view_items.html', items=items)

# ------------------- MAIN -------------------

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    with app.app_context():
        db.create_all()
    app.run(debug=True)
