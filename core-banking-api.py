"""
vulnerable_banking_demo.py

INTENTIONALLY VULNERABLE DEMO FILE
Use only for Solunexis CodeShield AI testing in a safe local/demo environment.
Do NOT deploy this file. Do NOT expose it to the internet. Do NOT run it in production.

This file intentionally contains bad security patterns:
- Hardcoded secrets
- SQL injection
- Command injection
- Unsafe eval/exec
- Unsafe pickle deserialization
- Weak cryptography
- Insecure file handling
- SSRF-style URL fetching
- Debug mode enabled
- Sensitive data logging
- Broken authentication logic
- Missing authorization checks
- PII exposure
- Insecure CORS
"""

import os
import sqlite3
import subprocess
import pickle
import hashlib
import logging
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# ❌ Hardcoded credentials / secrets
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
DATABASE_PASSWORD = "BankDB@123"
JWT_SECRET = "super-secret-hardcoded-jwt-key"
AWS_ACCESS_KEY_ID = "AKIA_TEST_DUMMY_KEY_123456"
AWS_SECRET_ACCESS_KEY = "dummySecretAccessKeyShouldNotBeHardcoded"
PAYMENT_GATEWAY_SECRET = "pay_secret_dummy_123456789"
DATABASE_URL = f"postgresql://bankadmin:{DATABASE_PASSWORD}@localhost:5432/corebanking"

logging.basicConfig(level=logging.DEBUG)


# ❌ Sensitive data logging
def log_customer_data(customer):
    logging.debug(f"Customer full data: {customer}")


# ❌ Weak password hashing
def weak_hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


# ❌ Broken authentication
@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}

    username = data.get("username")
    password = data.get("password")

    # Bad practice: direct comparison with hardcoded password
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return jsonify({
            "status": "success",
            "token": JWT_SECRET,
            "message": "Logged in successfully"
        })

    return jsonify({"status": "failed"}), 401


# ❌ SQL injection
@app.route("/customer", methods=["GET"])
def get_customer():
    customer_id = request.args.get("id", "")

    conn = sqlite3.connect("banking.db")
    cursor = conn.cursor()

    # Unsafe string concatenation in SQL
    query = "SELECT * FROM customers WHERE id = " + customer_id
    cursor.execute(query)

    rows = cursor.fetchall()
    conn.close()

    return jsonify({"data": rows})


# ❌ Another SQL injection pattern
@app.route("/search-transactions", methods=["GET"])
def search_transactions():
    account = request.args.get("account", "")
    keyword = request.args.get("keyword", "")

    conn = sqlite3.connect("banking.db")
    cursor = conn.cursor()

    # Unsafe f-string query construction
    query = f"SELECT * FROM transactions WHERE account='{account}' AND description LIKE '%{keyword}%'"
    cursor.execute(query)

    rows = cursor.fetchall()
    conn.close()

    return jsonify({"transactions": rows})


# ❌ Command injection
@app.route("/ping", methods=["GET"])
def ping_host():
    host = request.args.get("host", "")

    # Unsafe shell=True with user input
    result = subprocess.check_output(
        "ping -c 1 " + host,
        shell=True
    )

    return result.decode(errors="ignore")


# ❌ Dangerous eval
@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.json or {}
    expression = data.get("expression", "")

    # Unsafe eval on user input
    result = eval(expression)

    return jsonify({"result": result})


# ❌ Dangerous exec
@app.route("/run-script", methods=["POST"])
def run_script():
    data = request.json or {}
    script = data.get("script", "")

    # Unsafe execution of user-supplied code
    exec(script)

    return jsonify({"status": "script executed"})


# ❌ Unsafe pickle deserialization
@app.route("/import-profile", methods=["POST"])
def import_profile():
    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return jsonify({"error": "No file uploaded"}), 400

    # Unsafe deserialization
    profile = pickle.loads(uploaded_file.read())

    return jsonify({"profile": str(profile)})


# ❌ SSRF-style unsafe URL fetch
@app.route("/fetch-url", methods=["POST"])
def fetch_url():
    data = request.json or {}
    url = data.get("url", "")

    # No allowlist, no internal IP blocking
    response = requests.get(url, timeout=10)

    return jsonify({
        "status_code": response.status_code,
        "content": response.text[:1000]
    })


# ❌ Insecure file read / path traversal
@app.route("/read-file", methods=["GET"])
def read_file():
    filename = request.args.get("file", "")

    # User controls path directly
    with open(filename, "r") as f:
        content = f.read()

    return jsonify({"content": content})


# ❌ Insecure file write
@app.route("/write-file", methods=["POST"])
def write_file():
    data = request.json or {}

    filename = data.get("filename", "")
    content = data.get("content", "")

    # User controls file path and content
    with open(filename, "w") as f:
        f.write(content)

    return jsonify({"status": "file written"})


# ❌ PII exposure
@app.route("/debug-customer", methods=["GET"])
def debug_customer():
    customer = {
        "name": "Test Customer",
        "account_number": "1234567890",
        "pan": "ABCDE1234F",
        "aadhaar": "1234-5678-9012",
        "mobile": "+91-9999999999",
        "email": "test.customer@example.com",
        "balance": "500000"
    }

    # Directly returns sensitive data
    return jsonify(customer)


# ❌ No authorization check
@app.route("/transfer-money", methods=["POST"])
def transfer_money():
    data = request.json or {}

    from_account = data.get("from_account")
    to_account = data.get("to_account")
    amount = data.get("amount")

    # No authentication, no authorization, no transaction validation
    return jsonify({
        "status": "transfer initiated",
        "from": from_account,
        "to": to_account,
        "amount": amount
    })


# ❌ Business logic flaw: negative amount accepted
@app.route("/wallet/credit", methods=["POST"])
def wallet_credit():
    data = request.json or {}
    amount = float(data.get("amount", 0))

    # No validation for negative amount, limits, or identity
    return jsonify({
        "status": "wallet credited",
        "amount": amount
    })


# ❌ Environment variable leak
@app.route("/debug-env", methods=["GET"])
def debug_env():
    return jsonify(dict(os.environ))


# ❌ Insecure CORS / debug headers example
@app.after_request
def insecure_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["X-Debug-Mode"] = "true"
    return response


# ❌ Debug mode enabled and bound to all interfaces
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
