import sqlite3
from datetime import datetime

class Subscription:
    def __init__(self, id=None, plan_name=None, price=None, monthly_leads=None, 
                 features=None, paddle_plan_id=None):
        self.id = id
        self.plan_name = plan_name
        self.price = price
        self.monthly_leads = monthly_leads
        self.features = features
        self.paddle_plan_id = paddle_plan_id
    
    @staticmethod
    def get_db_connection():
        conn = sqlite3.connect('src/database/app.db')
        conn.row_factory = sqlite3.Row
        return conn
    
    def save(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        if self.id:
            # Update existing subscription
            cursor.execute('''
                UPDATE subscriptions SET plan_name=?, price=?, monthly_leads=?, 
                features=?, paddle_plan_id=?
                WHERE id=?
            ''', (self.plan_name, self.price, self.monthly_leads, 
                  self.features, self.paddle_plan_id, self.id))
        else:
            # Create new subscription
            cursor.execute('''
                INSERT INTO subscriptions (plan_name, price, monthly_leads, features, paddle_plan_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.plan_name, self.price, self.monthly_leads, 
                  self.features, self.paddle_plan_id))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self.id
    
    @classmethod
    def find_by_id(cls, subscription_id):
        conn = cls.get_db_connection()
        sub_data = conn.execute('SELECT * FROM subscriptions WHERE id = ?', (subscription_id,)).fetchone()
        conn.close()
        
        if sub_data:
            return cls(
                id=sub_data['id'],
                plan_name=sub_data['plan_name'],
                price=sub_data['price'],
                monthly_leads=sub_data['monthly_leads'],
                features=sub_data['features'],
                paddle_plan_id=sub_data['paddle_plan_id']
            )
        return None
    
    @classmethod
    def find_by_plan_name(cls, plan_name):
        conn = cls.get_db_connection()
        sub_data = conn.execute('SELECT * FROM subscriptions WHERE plan_name = ?', (plan_name,)).fetchone()
        conn.close()
        
        if sub_data:
            return cls(
                id=sub_data['id'],
                plan_name=sub_data['plan_name'],
                price=sub_data['price'],
                monthly_leads=sub_data['monthly_leads'],
                features=sub_data['features'],
                paddle_plan_id=sub_data['paddle_plan_id']
            )
        return None
    
    @classmethod
    def find_by_paddle_plan_id(cls, paddle_plan_id):
        conn = cls.get_db_connection()
        sub_data = conn.execute('SELECT * FROM subscriptions WHERE paddle_plan_id = ?', (paddle_plan_id,)).fetchone()
        conn.close()
        
        if sub_data:
            return cls(
                id=sub_data['id'],
                plan_name=sub_data['plan_name'],
                price=sub_data['price'],
                monthly_leads=sub_data['monthly_leads'],
                features=sub_data['features'],
                paddle_plan_id=sub_data['paddle_plan_id']
            )
        return None
    
    @classmethod
    def get_all_plans(cls):
        conn = cls.get_db_connection()
        plans_data = conn.execute('SELECT * FROM subscriptions ORDER BY price ASC').fetchall()
        conn.close()
        
        plans = []
        for plan_data in plans_data:
            plans.append(cls(
                id=plan_data['id'],
                plan_name=plan_data['plan_name'],
                price=plan_data['price'],
                monthly_leads=plan_data['monthly_leads'],
                features=plan_data['features'],
                paddle_plan_id=plan_data['paddle_plan_id']
            ))
        
        return plans
    
    def get_features_list(self):
        """Convert features string to list"""
        if self.features:
            return [feature.strip() for feature in self.features.split(',')]
        return []
    
    def to_dict(self):
        """Convert subscription object to dictionary"""
        return {
            'id': self.id,
            'plan_name': self.plan_name,
            'price': self.price,
            'monthly_leads': self.monthly_leads,
            'features': self.features,
            'features_list': self.get_features_list(),
            'paddle_plan_id': self.paddle_plan_id
        }
    
    @classmethod
    def initialize_default_plans(cls):
        """Initialize default subscription plans"""
        plans = [
            {
                'plan_name': 'Basic',
                'price': 9.0,
                'monthly_leads': 50,
                'features': 'Basic lead generation, PDF reports, Email support',
                'paddle_plan_id': 'plan_basic_9'
            },
            {
                'plan_name': 'Professional',
                'price': 19.0,
                'monthly_leads': 150,
                'features': 'Advanced lead generation, Priority support, Custom templates',
                'paddle_plan_id': 'plan_pro_19'
            },
            {
                'plan_name': 'Enterprise',
                'price': 29.0,
                'monthly_leads': 500,
                'features': 'Unlimited leads, Premium support, API access, Custom branding',
                'paddle_plan_id': 'plan_enterprise_29'
            }
        ]
        
        for plan_data in plans:
            # Check if plan already exists
            existing = cls.find_by_plan_name(plan_data['plan_name'])
            if not existing:
                plan = cls(**plan_data)
                plan.save()
    
    def is_unlimited(self):
        """Check if this plan has unlimited leads"""
        return self.monthly_leads >= 500  # Enterprise plan or higher
    
    def get_plan_color(self):
        """Get color scheme for the plan"""
        colors = {
            'Basic': '#28a745',      # Green
            'Professional': '#007bff', # Blue
            'Enterprise': '#6f42c1'   # Purple
        }
        return colors.get(self.plan_name, '#6c757d')  # Default gray

