from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'college_secret'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Create upload folder if missing
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed image formats
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------------- Database Connection ----------------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- Generate Token ----------------
def generate_token():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT MAX(token_number) FROM grievances")
    last = cur.fetchone()[0]
    next_token = 1 if last is None else last + 1
    conn.close()
    return next_token

# ---------------- Home ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------- Student: Submit Grievance ----------------
@app.route('/submit', methods=['GET', 'POST'])
def submit_grievance():
    if request.method == 'POST':
        name = request.form['name']
        usn = request.form['usn']
        department = request.form['department']
        category = request.form['category']
        description = request.form['description']
        location = request.form['location']
        date = datetime.now().strftime("%Y-%m-%d %H:%M")
        token = generate_token()

        # Handle image upload
        file = request.files['photo']
        photo_path = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{token}_{filename}")
            file.save(photo_path)

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO grievances (name, usn, department, category, description, location, photo, token_number, status, date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, usn, department, category, description, location, photo_path, token, 'Pending', date))
        conn.commit()
        conn.close()

        flash(f'Grievance submitted successfully! Your token number is {token}', 'success')
        return render_template('success.html', token=token)
    return render_template('student_submit.html')

# ---------------- Track Grievance ----------------
@app.route('/track', methods=['GET', 'POST'])
def track_grievance():
    grievance = None
    if request.method == 'POST':
        token = request.form['token']
        conn = get_db_connection()
        grievance = conn.execute('SELECT * FROM grievances WHERE token_number = ?', (token,)).fetchone()
        conn.close()
    return render_template('track.html', grievance=grievance)

# ---------------- Admin Login ----------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('admin_login.html')

# ---------------- Admin Dashboard ----------------
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    grievances = conn.execute('SELECT * FROM grievances ORDER BY date DESC').fetchall()
    conn.close()
    return render_template('admin_dashboard.html', grievances=grievances)

# ---------------- Resolve Grievance ----------------
@app.route('/resolve/<int:token>')
def resolve_grievance(token):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    conn.execute("UPDATE grievances SET status = 'Resolved' WHERE token_number = ?", (token,))
    conn.commit()
    conn.close()
    flash('Grievance marked as resolved.', 'success')
    return redirect(url_for('admin_dashboard'))

# ---------------- Logout ----------------
@app.route('/logout')
def logout():
    session.pop('admin', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('admin_login'))

# ---------------- Main ----------------
if __name__ == '__main__':
    app.run(debug=True)
