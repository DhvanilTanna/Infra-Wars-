#!/usr/bin/env python3
"""
SecureShop - E-commerce Application
WARNING: This application contains intentional security vulnerabilities for educational purposes.
DO NOT use in production environments.
"""

from flask import Flask, request, render_template, redirect, url_for, session, jsonify, make_response
import sqlite3
import hashlib
import os
import subprocess
import pickle
import base64
from datetime import datetime, timedelta
import jwt
import requests

app = Flask(__name__)
app.secret_key = "super_secret_key_123"  # BUG 1: Hardcoded secret key

# Database setup
def init_db():
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            email TEXT,
            password TEXT,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            description TEXT,
            price REAL,
            stock INTEGER,
            image_url TEXT
        )
    ''')
    
    # Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            total_price REAL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Insert sample data
    cursor.execute("INSERT OR IGNORE INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)",
                   ('admin', 'admin@secureshop.com', hashlib.md5('admin123'.encode()).hexdigest(), 1))
    
    cursor.execute("INSERT OR IGNORE INTO products (name, description, price, stock, image_url) VALUES (?, ?, ?, ?, ?)",
                   ('Laptop', 'High-performance laptop', 999.99, 10, '/static/laptop.jpg'))
    
    cursor.execute("INSERT OR IGNORE INTO products (name, description, price, stock, image_url) VALUES (?, ?, ?, ?, ?)",
                   ('Smartphone', 'Latest smartphone model', 699.99, 15, '/static/phone.jpg'))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    # BUG 2: SQL Injection vulnerability
    search = request.args.get('search', '')
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    
    if search:
        # Vulnerable SQL query - direct string concatenation
        query = f"SELECT * FROM products WHERE name LIKE '%{search}%' OR description LIKE '%{search}%'"
        cursor.execute(query)
    else:
        cursor.execute("SELECT * FROM products")
    
    products = cursor.fetchall()
    conn.close()
    
    return render_template('index.html', products=products, search=search)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # BUG 3: Weak password hashing (MD5)
        password_hash = hashlib.md5(password.encode()).hexdigest()
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password_hash))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['is_admin'] = user[4]
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # BUG 4: No input validation/sanitization
        password_hash = hashlib.md5(password.encode()).hexdigest()
        
        conn = sqlite3.connect('shop.db')
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                          (username, email, password_hash))
            conn.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error='Username already exists')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE user_id = ?", (session['user_id'],))
    orders = cursor.fetchall()
    conn.close()
    
    return render_template('dashboard.html', orders=orders)

@app.route('/admin')
def admin():
    # BUG 5: Insecure Direct Object Reference - no proper authorization check
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Only checks if user is logged in, not if they're actually admin
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    conn.close()
    
    return render_template('admin.html', users=users, orders=orders)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # BUG 6: XSS vulnerability - user input not escaped
    user_comment = request.args.get('comment', '')
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template('profile.html', user=user, comment=user_comment)

@app.route('/api/user/<int:user_id>')
def api_get_user(user_id):
    # BUG 7: Missing authentication on API endpoint
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, is_admin FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return jsonify({
            'id': user[0],
            'username': user[1],
            'email': user[2],
            'is_admin': user[3]
        })
    return jsonify({'error': 'User not found'}), 404

@app.route('/backup')
def backup():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # BUG 8: Command injection vulnerability
    backup_name = request.args.get('name', 'backup')
    
    # Dangerous: user input directly passed to shell command
    command = f"cp shop.db backups/{backup_name}.db"
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            return jsonify({'status': 'success', 'message': 'Backup created successfully'})
        else:
            return jsonify({'status': 'error', 'message': 'Backup failed'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/order', methods=['POST'])
def create_order():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])
    
    conn = sqlite3.connect('shop.db')
    cursor = conn.cursor()
    cursor.execute("SELECT price FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if product:
        total_price = product[0] * quantity
        cursor.execute("INSERT INTO orders (user_id, product_id, quantity, total_price) VALUES (?, ?, ?, ?)",
                      (session['user_id'], product_id, quantity, total_price))
        conn.commit()
    
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    # Create backups directory
    os.makedirs('backups', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=8080)
