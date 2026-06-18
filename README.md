1- MONTH CYBERSECURITY INTERNSHIP PROJECT (Secure Web Application with Admin Panel (Flask))

---

🔐 Secure Web Application with Admin Panel (Flask)

📌 Project Overview

This project is a "secure web application built using Flask" that simulates a real-world cybersecurity system. It includes authentication, role-based access control, security logging, analytics dashboard, and admin management features.

It is designed as an internship-level cybersecurity project demonstrating secure coding practices and basic security monitoring.

---

🚀 Features

 🔐 Authentication System

* User Registration
* Secure Login System
* Password Hashing (Werkzeug)
* Session Management
* Logout Functionality

---

 👤 Role-Based Access Control

* Admin Role
* User Role
* Access restriction for admin routes

---

🛡️ Security Features

* Login attempt tracking
* Failed login detection
* Brute-force protection
* Security logs monitoring



 📊 Admin Dashboard

* Total users overview
* User management system
* Delete user functionality
* System status panel

---

 📈 Analytics Dashboard

* Total users count
* Successful login count
* Failed login count
* Visual charts using Chart.js

---

 📝 Logging System

* Login activity tracking
* Failed login attempts logging
* Timestamp-based security logs

---

 🔍 Additional Features

* User search functionality
* Recent activity monitoring
* User profile page

---

🛠️ Tech Stack

* Python 3
* Flask
* SQLite3
* HTML5
* CSS3
* JavaScript
* Chart.js

---

📁 Project Structure

```text
secure-web-app/
│
├── app.py
├── database.db (not uploaded to GitHub)
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── admin.html
│   ├── logs.html
│   ├── analytics.html
│   └── profile.html
│
├── static/
│   └── style.css
│
└── screenshots/
```

---

⚙️ Installation & Setup

 1️⃣ Clone the repository

</> bash
git clone https://github.com/yourusername/secure-web-app-flask.git
```

---

 2️⃣ Move into project directory

```bash
cd secure-web-app-flask
```

---

 3️⃣ Create virtual environment (optional but recommended)

```bash
python -m venv venv
```

Activate:

* Windows:

```bash
venv\Scripts\activate
```

* Mac/Linux:

```bash
source venv/bin/activate
```

---

4️⃣ Install dependencies

```bash
pip install flask werkzeug
```

If email/PDF features added:

```bash
pip install reportlab matplotlib
```

---

 5️⃣ Run the application

```bash
python app.py
```

Open in browser:

```text
http://127.0.0.1:5000
```

---

🔑 Default Admin Credentials

```text
Username: admin
Password: admin123
```

---

📊 Screenshots

(Add screenshots here after uploading)

* Login Page
* Admin Dashboard
* Analytics Page
* Logs Page
* User Dashboard

---

🔐 Security Concepts Covered

* Authentication & Authorization
* Session Management
* Password Hashing
* Brute Force Protection
* Logging & Monitoring
* Role-Based Access Control

---

🎯 Learning Outcomes

* Understanding secure web application development
* Implementing authentication systems
* Building admin dashboards
* Working with SQLite databases
* Basic cybersecurity monitoring system design

---

🚀 Future Improvements

* JWT Authentication
* REST API integration
* Real-time attack detection
* Cloud deployment (AWS / Azure)
* Docker containerization
* Machine Learning-based anomaly detection

---

👨‍💻 Author

NAVEEN E
B.Sc Cybersecurity Student
Internship Project – Secure Web Application

---
📜 License
This project is for educational and internship purposes only.

---

