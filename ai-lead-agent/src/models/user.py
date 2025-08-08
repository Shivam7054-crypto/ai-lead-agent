import sqlite3
import hashlib
from datetime import datetime

class User:
    def __init__(self, id=None, email=None, password_hash=None, subscription_plan='free', 
                 subscription_status='inactive', paddle_subscription_id=None, 
                 created_at=None, leads_generated=0, monthly_limit=0):
        self.id = id
        self.email = email
        self.password_hash = password_hash
        self.subscription_plan = subscription_plan
        self.subscription_status = subscription_status
        self.paddle_subscription_id = paddle_subscription_id
        self.created_at = created_at or datetime.now()
        self.leads_generated = leads_generated
        self.monthly_limit = monthly_limit
    
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password, hash):
        return hashlib.sha256(password.encode()).hexdigest() == hash
    
    @staticmethod
    def get_db_connection():
        conn = sqlite3.connect('src/database/app.db')
        conn.row_factory = sqlite3.Row
        return conn
    
    def save(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        if self.id:
            # Update existing user
            cursor.execute('''
                UPDATE users SET email=?, password_hash=?, subscription_plan=?, 
                subscription_status=?, paddle_subscription_id=?, leads_generated=?, monthly_limit=?
                WHERE id=?
            ''', (self.email, self.password_hash, self.subscription_plan, 
                  self.subscription_status, self.paddle_subscription_id, 
                  self.leads_generated, self.monthly_limit, self.id))
        else:
            # Create new user
            cursor.execute('''
                INSERT INTO users (email, password_hash, subscription_plan, subscription_status, 
                paddle_subscription_id, leads_generated, monthly_limit)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (self.email, self.password_hash, self.subscription_plan, 
                  self.subscription_status, self.paddle_subscription_id, 
                  self.leads_generated, self.monthly_limit))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self.id
    
    @classmethod
    def find_by_email(cls, email):
        conn = cls.get_db_connection()
        user_data = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user_data:
            return cls(
                id=user_data['id'],
                email=user_data['email'],
                password_hash=user_data['password_hash'],
                subscription_plan=user_data['subscription_plan'],
                subscription_status=user_data['subscription_status'],
                paddle_subscription_id=user_data['paddle_subscription_id'],
                created_at=user_data['created_at'],
                leads_generated=user_data['leads_generated'],
                monthly_limit=user_data['monthly_limit']
            )
        return None
    
    @classmethod
    def find_by_id(cls, user_id):
        conn = cls.get_db_connection()
        user_data = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        
        if user_data:
            return cls(
                id=user_data['id'],
                email=user_data['email'],
                password_hash=user_data['password_hash'],
                subscription_plan=user_data['subscription_plan'],
                subscription_status=user_data['subscription_status'],
                paddle_subscription_id=user_data['paddle_subscription_id'],
                created_at=user_data['created_at'],
                leads_generated=user_data['leads_generated'],
                monthly_limit=user_data['monthly_limit']
            )
        return None
    
    def can_generate_leads(self):
        """Check if user can generate more leads based on their plan"""
        if self.subscription_status != 'active':
            return False
        
        if self.monthly_limit == 0:  # Unlimited
            return True
            
        return self.leads_generated < self.monthly_limit
    
    def increment_leads_count(self):
        """Increment the leads generated count"""
        self.leads_generated += 1
        self.save()
    
    def reset_monthly_count(self):
        """Reset monthly leads count (called at the beginning of each month)"""
        self.leads_generated = 0
        self.save()
    
    def update_subscription(self, plan, status, paddle_id=None):
        """Update user subscription details"""
        self.subscription_plan = plan
        self.subscription_status = status
        self.paddle_subscription_id = paddle_id
        
        # Set monthly limits based on plan
        plan_limits = {
            'basic': 50,
            'professional': 150,
            'enterprise': 500
        }
        self.monthly_limit = plan_limits.get(plan.lower(), 0)
        self.save()

