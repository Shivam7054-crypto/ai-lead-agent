from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for
from flask_cors import CORS
import sqlite3
import os
import json
import requests
from datetime import datetime, timedelta
import hashlib
import secrets
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import io
import base64

# Import routes
from routes.user import user_bp
from routes.leads import leads_bp

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = secrets.token_hex(16)
CORS(app, origins="*")

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api/user')
app.register_blueprint(leads_bp, url_prefix='/api/leads')

# Configuration
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', 'your-groq-api-key-here')
GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions'
PADDLE_VENDOR_ID = os.environ.get('PADDLE_VENDOR_ID', 'your-paddle-vendor-id')
PADDLE_API_KEY = os.environ.get('PADDLE_API_KEY', 'your-paddle-api-key')

# Database initialization
def init_db():
    conn = sqlite3.connect('src/database/app.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            subscription_plan TEXT DEFAULT 'free',
            subscription_status TEXT DEFAULT 'inactive',
            paddle_subscription_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            leads_generated INTEGER DEFAULT 0,
            monthly_limit INTEGER DEFAULT 0
        )
    ''')
    
    # Leads table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            business_type TEXT NOT NULL,
            target_audience TEXT NOT NULL,
            location TEXT NOT NULL,
            budget_range TEXT NOT NULL,
            lead_data TEXT NOT NULL,
            pdf_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Subscriptions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_name TEXT NOT NULL,
            price REAL NOT NULL,
            monthly_leads INTEGER NOT NULL,
            features TEXT NOT NULL,
            paddle_plan_id TEXT NOT NULL
        )
    ''')
    
    # Insert default subscription plans
    plans = [
        ('Basic', 9.0, 50, 'Basic lead generation, PDF reports, Email support', 'plan_basic_9'),
        ('Professional', 19.0, 150, 'Advanced lead generation, Priority support, Custom templates', 'plan_pro_19'),
        ('Enterprise', 29.0, 500, 'Unlimited leads, Premium support, API access, Custom branding', 'plan_enterprise_29')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO subscriptions (plan_name, price, monthly_leads, features, paddle_plan_id)
        VALUES (?, ?, ?, ?, ?)
    ''', plans)
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Helper functions
def get_db_connection():
    conn = sqlite3.connect('src/database/app.db')
    conn.row_factory = sqlite3.Row
    return conn

# Paddle webhook handler
@app.route('/paddle/webhook', methods=['POST'])
def paddle_webhook():
    """Handle Paddle webhook events"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        event_type = data.get('alert_name')
        
        if event_type == 'subscription_created':
            handle_subscription_created(data)
        elif event_type == 'subscription_updated':
            handle_subscription_updated(data)
        elif event_type == 'subscription_cancelled':
            handle_subscription_cancelled(data)
        elif event_type == 'subscription_payment_succeeded':
            handle_payment_succeeded(data)
        elif event_type == 'subscription_payment_failed':
            handle_payment_failed(data)
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        print(f"Paddle webhook error: {e}")
        return jsonify({'error': str(e)}), 500

def handle_subscription_created(data):
    """Handle new subscription creation"""
    try:
        user_email = data.get('email')
        paddle_subscription_id = data.get('subscription_id')
        plan_id = data.get('subscription_plan_id')
        
        # Find user by email
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (user_email,)).fetchone()
        
        if user:
            # Map Paddle plan ID to our plan names
            plan_mapping = {
                'plan_basic_9': 'basic',
                'plan_pro_19': 'professional',
                'plan_enterprise_29': 'enterprise'
            }
            
            plan_name = plan_mapping.get(plan_id, 'basic')
            
            # Update user subscription
            conn.execute('''
                UPDATE users SET subscription_plan = ?, subscription_status = ?, 
                paddle_subscription_id = ?, monthly_limit = ?
                WHERE email = ?
            ''', (plan_name, 'active', paddle_subscription_id, 
                  50 if plan_name == 'basic' else 150 if plan_name == 'professional' else 500, 
                  user_email))
            conn.commit()
        
        conn.close()
        
    except Exception as e:
        print(f"Error handling subscription creation: {e}")

def handle_subscription_updated(data):
    """Handle subscription updates"""
    try:
        paddle_subscription_id = data.get('subscription_id')
        status = data.get('status')
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE users SET subscription_status = ?
            WHERE paddle_subscription_id = ?
        ''', (status, paddle_subscription_id))
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error handling subscription update: {e}")

def handle_subscription_cancelled(data):
    """Handle subscription cancellation"""
    try:
        paddle_subscription_id = data.get('subscription_id')
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE users SET subscription_status = 'cancelled'
            WHERE paddle_subscription_id = ?
        ''', (paddle_subscription_id,))
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error handling subscription cancellation: {e}")

def handle_payment_succeeded(data):
    """Handle successful payment"""
    try:
        paddle_subscription_id = data.get('subscription_id')
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE users SET subscription_status = 'active'
            WHERE paddle_subscription_id = ?
        ''', (paddle_subscription_id,))
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error handling payment success: {e}")

def handle_payment_failed(data):
    """Handle failed payment"""
    try:
        paddle_subscription_id = data.get('subscription_id')
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE users SET subscription_status = 'past_due'
            WHERE paddle_subscription_id = ?
        ''', (paddle_subscription_id,))
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error handling payment failure: {e}")

# Main routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/pricing')
def pricing():
    conn = get_db_connection()
    plans = conn.execute('SELECT * FROM subscriptions ORDER BY price ASC').fetchall()
    conn.close()
    return render_template('pricing.html', plans=plans)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    leads = conn.execute('SELECT * FROM leads WHERE user_id = ? ORDER BY created_at DESC LIMIT 10', 
                        (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('dashboard.html', user=user, leads=leads)

@app.route('/generate')
def generate_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('generate.html')

@app.route('/history')
def history_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('history.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

# API endpoint to get subscription plans
@app.route('/api/plans')
def get_plans():
    conn = get_db_connection()
    plans = conn.execute('SELECT * FROM subscriptions ORDER BY price ASC').fetchall()
    conn.close()
    
    plans_list = []
    for plan in plans:
        plans_list.append({
            'id': plan['id'],
            'plan_name': plan['plan_name'],
            'price': plan['price'],
            'monthly_leads': plan['monthly_leads'],
            'features': plan['features'].split(', '),
            'paddle_plan_id': plan['paddle_plan_id']
        })
    
    return jsonify({'plans': plans_list})

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

