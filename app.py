from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import smtplib
from email.mime.text import MIMEText
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas 
from flask import send_file

app = Flask(__name__)
app.secret_key = "change_this_to_a_random_secret_key"

# Track failed login attempts
failed_attempts = {}

def send_alert(username):

    sender_email = "your_email@gmail.com"
    sender_password = "your_gmail_app_password"

    receiver_email = "your_email@gmail.com"

    subject = "Security Alert - Multiple Failed Login Attempts"

    body = f"""
Security Alert

User: {username}

More than 5 failed login attempts were detected.

Please investigate immediately.
"""

    msg = MIMEText(body)

    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = receiver_email

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()

        server.login(
            sender_email,
            sender_password
        )

        server.send_message(msg)

        server.quit()

        print("Alert Email Sent")

    except Exception as e:
        print("Email Error:", e)


# -----------------------------
# DATABASE SETUP
# -----------------------------
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')

    # Logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


# -----------------------------
# CREATE DEFAULT ADMIN
# -----------------------------
def create_admin():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=?",
        ("admin",)
    )

    admin = cursor.fetchone()

    if not admin:
        cursor.execute(
            "INSERT INTO users(username,password,role) VALUES (?,?,?)",
            (
                "admin",
                generate_password_hash("admin123"),
                "admin"
            )
        )

    conn.commit()
    conn.close()


init_db()
create_admin()


# -----------------------------
# HOME
# -----------------------------
@app.route('/')
def home():
    return render_template('index.html')


# -----------------------------
# REGISTER
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES (?,?)",
                (username, hashed_password)
            )

            conn.commit()

            cursor.execute(
                "INSERT INTO logs(username,action) VALUES (?,?)",
                (username, "Account Registered")
            )

            conn.commit()

            return redirect('/login')

        except sqlite3.IntegrityError:
            return "Username already exists"

        finally:
            conn.close()

    return render_template('register.html')


# -----------------------------
# LOGIN
# -----------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Brute-force protection
        if failed_attempts.get(username, 0) >= 5:

           send_alert(username)

           return """
         Account temporarily locked due to multiple failed login attempts.
         Administrator has been notified.
         """

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):

            session['user'] = user[1]
            session['role'] = user[3]

            failed_attempts[username] = 0

            cursor.execute(
                "INSERT INTO logs(username,action) VALUES (?,?)",
                (username, "Successful Login")
            )

            conn.commit()
            conn.close()

            if user[3] == "admin":
                return redirect('/admin')

            return redirect('/dashboard')

        else:

            failed_attempts[username] = failed_attempts.get(username, 0) + 1
            if failed_attempts[username] == 5:
                send_alert(username)

            cursor.execute(
                "INSERT INTO logs(username,action) VALUES (?,?)",
                (username, "Failed Login Attempt")
            )

            conn.commit()
            conn.close()

            return "Invalid Credentials"

    return render_template('login.html')


# -----------------------------
# USER DASHBOARD
# -----------------------------
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    return render_template(
        'dashboard.html',
        username=session['user']
    )

#========================================
#profile page
#========================================

@app.route('/profile')
def profile():

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, role FROM users WHERE username=?",
        (session['user'],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        'profile.html',
        user=user
    )

# -----------------------------
# ADMIN PANEL
# -----------------------------

@app.route('/admin')
def admin():

    if 'user' not in session:
        return redirect('/login')

    if session.get('role') != 'admin':
        return "Access Denied"

    search = request.args.get('search', '')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if search:

        cursor.execute(
            """
            SELECT id, username, role
            FROM users
            WHERE username LIKE ?
            ORDER BY id DESC
            """,
            (f'%{search}%',)
        )

    else:

        cursor.execute(
            """
            SELECT id, username, role
            FROM users
            ORDER BY id DESC
            """
        )

    users = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        users=users,
        total_users=total_users
    )

# -----------------------------
# DELETE USER
# -----------------------------
@app.route('/delete/<int:user_id>')
def delete_user(user_id):

    if 'user' not in session:
        return redirect('/login')

    if session.get('role') != 'admin':
        return "Access Denied"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Prevent deleting admin account
    cursor.execute(
        "SELECT role FROM users WHERE id=?",
        (user_id,)
    )

    user = cursor.fetchone()

    if user and user[0] == 'admin':
        conn.close()
        return "Admin account cannot be deleted"

    cursor.execute(
        "DELETE FROM users WHERE id=?",
        (user_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/admin')


# -----------------------------
# VIEW LOGS
# -----------------------------
@app.route('/admin/logs')
def view_logs():

    if 'user' not in session:
        return redirect('/login')

    if session.get('role') != 'admin':
        return "Access Denied"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM logs
        ORDER BY timestamp DESC
    """)

    logs = cursor.fetchall()

    conn.close()

    return render_template(
        'logs.html',
        logs=logs
    )


# -----------------------------
# ANALYTICS PAGE
# -----------------------------
@app.route('/admin/analytics')
def analytics():

    if 'user' not in session:
        return redirect('/login')

    if session.get('role') != 'admin':
        return "Access Denied"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM logs
        WHERE action='Successful Login'
    """)
    total_success = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM logs
        WHERE action='Failed Login Attempt'
    """)
    total_failed = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'analytics.html',
        total_users=total_users,
        total_success=total_success,
        total_failed=total_failed
    )

#===============================
#recent
#==============================
@app.route('/admin/recent')
def recent_activity():

    if 'user' not in session:
        return redirect('/login')

    if session.get('role') != 'admin':
        return "Access Denied"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, action, timestamp
        FROM logs
        ORDER BY timestamp DESC
        LIMIT 10
    """)

    logs = cursor.fetchall()

    conn.close()

    return render_template(
        'recent.html',
        logs=logs
    )

#==========================================
#  PDF SECURITY REPORT EXPORT
#=========================================

@app.route('/admin/download-report')
def download_report():

    if session.get('role') != 'admin':
        return "Access Denied"

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM logs")
    logs = cursor.fetchall()

    conn.close()

    file_name = "security_report.pdf"
    c = canvas.Canvas(file_name, pagesize=letter)

    y = 750
    c.drawString(200, 800, "Security Audit Report")

    for log in logs:
        c.drawString(50, y, f"{log[1]} - {log[2]} - {log[3]}")
        y -= 20

    c.save()

    return send_file(
    file_name,
    as_attachment=True
)

# -----------------------------
# LOGOUT
# -----------------------------
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)