from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from models import db, User
from werkzeug.utils import secure_filename
import os
from PyPDF2 import PdfReader
from transformers import pipeline  # Hugging Face for summarization

app = Flask(_name_)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'  # Change in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
db.init_app(app)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load summarization model (downloads on first run, ~500MB)
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

with app.app_context():
    db.create_all()  # Create DB tables

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered!')
            return render_template('register.html')
        user = User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['email'] = user.email
            return redirect(url_for('dashboard'))
        flash('Invalid email or password!')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', email=session['email'])

@app.route('/summarize', methods=['GET', 'POST'])
def summarize():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected!')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No file selected!')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Extract text from PDF
            reader = PdfReader(filepath)
            text = ''
            for page in reader.pages:
                text += page.extract_text() + '\n'
            
            # Summarize (limit text to 1000 chars for model; adjust as needed)
            if len(text) > 1000:
                text = text[:1000]  # Truncate for demo; use chunking in production
            
            summary = summarizer(text, max_length=150, min_length=50, do_sample=False)[0]['summary_text']
            
            # Clean up file
            os.remove(filepath)
            
            return render_template('summarize.html', summary=summary, original_text=text[:500] + '...' if len(text) > 500 else text)
        flash('Invalid file type! Only PDFs allowed.')
    return render_template('summarize.html')

if _name_ == '_main_':
    app.run(debug=True)