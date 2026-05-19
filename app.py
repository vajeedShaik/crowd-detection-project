from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from detect  import get_crowd_count  # Importing function from detectvideo.py

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Initialize DB
def init_db():
    conn = sqlite3.connect('users.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL
                    )''')
    conn.close()

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('users.db')
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash('Registered successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('users.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()
        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    full_username = session['username']
    # Extract name before @ if email is used
    display_name = full_username.split('@')[0] if '@' in full_username else full_username

    return render_template('dashboard.html', username=display_name.capitalize())

@app.route('/get_count', methods=['POST'])
def get_count():
    if 'username' not in session:
        return redirect(url_for('login'))

    count = get_crowd_count('uploads/rcb_video1.mp4')
    alert_message = None

    if count > 50:
        alert_message = f'⚠️ Alert: Crowd size too large! Count = {count}'
    else:
        alert_message = f'✅ Safe: Crowd Count = {count}'

    return render_template('dashboard.html', username=session['username'], count=count, alert=alert_message)

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
