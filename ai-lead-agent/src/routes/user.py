from flask import Blueprint, request, jsonify, session, redirect, url_for, render_template
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from models.subscription import Subscription

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Check if user already exists
        existing_user = User.find_by_email(email)
        if existing_user:
            return jsonify({'error': 'User already exists'}), 400
        
        # Create new user
        user = User(
            email=email,
            password_hash=User.hash_password(password)
        )
        user_id = user.save()
        
        # Set session
        session['user_id'] = user_id
        session['user_email'] = email
        
        if request.is_json:
            return jsonify({
                'message': 'User registered successfully',
                'user_id': user_id,
                'redirect': '/dashboard'
            }), 201
        else:
            return redirect(url_for('dashboard'))
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user
        user = User.find_by_email(email)
        if not user or not User.verify_password(password, user.password_hash):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Set session
        session['user_id'] = user.id
        session['user_email'] = user.email
        
        if request.is_json:
            return jsonify({
                'message': 'Login successful',
                'user_id': user.id,
                'redirect': '/dashboard'
            }), 200
        else:
            return redirect(url_for('dashboard'))
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/logout', methods=['POST', 'GET'])
def logout():
    session.clear()
    if request.is_json:
        return jsonify({'message': 'Logged out successfully'}), 200
    else:
        return redirect(url_for('index'))

@user_bp.route('/profile', methods=['GET'])
def profile():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        user = User.find_by_id(session['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get subscription details
        subscription = Subscription.find_by_plan_name(user.subscription_plan.title()) if user.subscription_plan != 'free' else None
        
        profile_data = {
            'id': user.id,
            'email': user.email,
            'subscription_plan': user.subscription_plan,
            'subscription_status': user.subscription_status,
            'leads_generated': user.leads_generated,
            'monthly_limit': user.monthly_limit,
            'can_generate_leads': user.can_generate_leads(),
            'subscription_details': subscription.to_dict() if subscription else None
        }
        
        if request.is_json:
            return jsonify(profile_data), 200
        else:
            return render_template('profile.html', user=profile_data)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/update-subscription', methods=['POST'])
def update_subscription():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        plan = data.get('plan')
        status = data.get('status')
        paddle_id = data.get('paddle_subscription_id')
        
        user = User.find_by_id(session['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.update_subscription(plan, status, paddle_id)
        
        return jsonify({'message': 'Subscription updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/check-auth', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        user = User.find_by_id(session['user_id'])
        if user:
            return jsonify({
                'authenticated': True,
                'user_id': user.id,
                'email': user.email,
                'subscription_plan': user.subscription_plan,
                'subscription_status': user.subscription_status
            }), 200
    
    return jsonify({'authenticated': False}), 200

@user_bp.route('/subscription-status', methods=['GET'])
def subscription_status():
    """Get user's subscription status and limits"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        user = User.find_by_id(session['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get current month's lead count
        from models.lead import Lead
        monthly_count = Lead.count_by_user_id_this_month(user.id)
        
        return jsonify({
            'subscription_plan': user.subscription_plan,
            'subscription_status': user.subscription_status,
            'monthly_limit': user.monthly_limit,
            'leads_generated_this_month': monthly_count,
            'can_generate_leads': user.can_generate_leads(),
            'remaining_leads': max(0, user.monthly_limit - monthly_count) if user.monthly_limit > 0 else 'unlimited'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset user password (simplified version)"""
    try:
        data = request.get_json()
        email = data.get('email')
        new_password = data.get('new_password')
        
        if not email or not new_password:
            return jsonify({'error': 'Email and new password are required'}), 400
        
        user = User.find_by_email(email)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.password_hash = User.hash_password(new_password)
        user.save()
        
        return jsonify({'message': 'Password reset successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

