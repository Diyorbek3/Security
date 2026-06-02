import os
import sqlite3
import subprocess
import hashlib
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# ✅ 1-fix: Hardcoded secret'lar .env fayldan olinadi
SECRET_KEY = os.getenv("SECRET_KEY")
DB_PASS = os.getenv("DB_PASS")

@app.route("/login", methods=["POST"])
def login():
    user = request.form.get("username", "")
    conn = sqlite3.connect("users.db")
    # ✅ 2-fix: SQL Injection oldi olindi (Parameterized query)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name=?", (user,))
    return jsonify({"status": "checked"})

@app.route("/hash")
def do_hash():
    data = request.args.get("data", "")
    # ✅ 3-fix: Zaif MD5 o'rniga xavfsiz SHA-256 + Salt ishlatildi
    salt = os.getenv("HASH_SALT", "default_salt_key").encode()
    hasher = hashlib.pbkdf2_hmac("sha256", data.encode(), salt, 100000)
    return hasher.hex()

@app.route("/run")
def run_cmd():
    cmd = request.args.get("cmd", "")
    # ✅ 4-fix: Shell Injection xavfi yo'q qilindi (shell=False va ruxsat berilgan buyruqlar filtri)
    # Tasodifiy buyruq kirmasligi uchun faqat xavfsiz argumentlar list ko'rinishida beriladi
    if cmd in ["ls", "pwd"]:
        res = subprocess.run([cmd], shell=False, capture_output=True, text=True)
        return res.stdout
    return "Ruxsat berilmagan buyruq", 400

@app.route("/fetch")
def fetch_url():
    url = request.args.get("url", "")
    import requests
    # ✅ 5-fix: SSL sertifikat tekshiruvi yoqildi (verify=True)
    try:
        response = requests.get(url, verify=True, timeout=5)
        return response.text
    except requests.exceptions.RequestException as e:
        return str(e), 400

if __name__ == "__main__":
    # ✅ 6-fix: Production'da debug o'chiriladi, faqat localhost'da eshitadi
    is_debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    app.run(debug=is_debug, host="127.0.0.1", port=5000)
