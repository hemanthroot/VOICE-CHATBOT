from flask import Flask, render_template, request,redirect,url_for,session
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
import os
import sqlite3
app = Flask(__name__)
# Configure LLM (Gemini example)
genai.configure(api_key=os.getenv("api"))
model = genai.GenerativeModel("models/gemini-flash-latest")
app.secret_key = "secret123"   # required for session
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
# Create table (run once automatically)
conn = get_db_connection()
conn.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
''')
conn.commit()
conn.close()
@app.route('/')
def Call():
    return redirect(url_for('register'))
# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        conn = get_db_connection()
        conn.execute(
        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email').strip()
        password = request.form.get('password').strip()
        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()
        if user:
            session['user'] = user['name']   # ✅ store login
            return redirect(url_for('chat'))
        else:
            return render_template('login.html', error="Invalid Login Details")

    return render_template('login.html')
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/chat', methods=['GET', 'POST'])
def chat():
    if 'user' not in session:
        return redirect(url_for('login'))   # 🔐 protection
    response_text = ""
    if request.method == 'POST':
        question = request.form.get('question')
        response = model.generate_content(question)
        response_text = response.text

    return render_template(
        'index.html',
        name=session['user'],
        answer=response_text
    )
if __name__ == "__main__":
    app.run(debug=True)
# @app.route("/chat", methods=["GET", "POST"])
# def home():
#     response_text = ""
#     if request.method == "POST":
#         user_question = request.form["question"]
#         response = model.generate_content(user_question)
#         response_text = response.text
#     return render_template("index.html", answer=response_text)

