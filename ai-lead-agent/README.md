# AI Lead Agent - Qualified Business Lead Generation Platform

A powerful AI-driven platform that generates qualified business leads using advanced machine learning algorithms. Built with Flask, integrated with Groq AI API, and featuring Paddle payment processing for global deployment.

## 🚀 Features

- **AI-Powered Lead Generation**: Uses Groq AI to generate highly qualified business leads
- **Global Payment Processing**: Integrated with Paddle for worldwide payment support
- **Subscription Management**: Multiple pricing tiers ($9, $19, $29) with different lead limits
- **PDF Report Generation**: Comprehensive PDF reports with detailed lead information
- **Responsive Web Interface**: Modern, mobile-friendly design
- **Real-time Dashboard**: Track usage, subscription status, and lead history
- **Secure Authentication**: User registration, login, and session management
- **Lead History**: View and download previously generated leads

## 📋 Requirements

- Python 3.11+
- Flask 2.3+
- SQLite (included)
- Groq API Key
- Paddle Account (for payments)

## 🛠 Installation & Setup

### 1. Extract the Application
```bash
unzip ai-lead-agent.zip
cd ai-lead-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory:
```bash
# Groq AI Configuration
GROQ_API_KEY=your_groq_api_key_here

# Paddle Payment Configuration
PADDLE_VENDOR_ID=your_paddle_vendor_id
PADDLE_API_KEY=your_paddle_api_key

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=your_secret_key_here
```

### 4. Database Initialization
The database will be automatically created when you first run the application. The SQLite database file will be created at `src/database/app.db`.

### 5. Run the Application

#### For Development:
```bash
cd src
python main.py
```

#### For Production (using Gunicorn):
```bash
gunicorn src.main:app --bind 0.0.0.0:5000
```

The application will be available at `http://localhost:5000`

## 🔧 Configuration

### Groq AI Setup
1. Sign up at [Groq](https://groq.com)
2. Get your API key from the dashboard
3. Add it to your `.env` file as `GROQ_API_KEY`

### Paddle Payment Setup
1. Create a Paddle account at [Paddle.com](https://paddle.com)
2. Set up your subscription plans:
   - Basic Plan: $9/month (50 leads)
   - Professional Plan: $19/month (150 leads)
   - Enterprise Plan: $29/month (500 leads)
3. Get your Vendor ID and API key
4. Update the plan IDs in `src/main.py` if needed
5. Configure webhook URL: `https://yourdomain.com/paddle/webhook`

## 🚀 Deployment

### Heroku Deployment
1. Install Heroku CLI
2. Create a new Heroku app:
```bash
heroku create your-app-name
```
3. Set environment variables:
```bash
heroku config:set GROQ_API_KEY=your_key
heroku config:set PADDLE_VENDOR_ID=your_vendor_id
heroku config:set PADDLE_API_KEY=your_api_key
```
4. Deploy:
```bash
git add .
git commit -m "Initial deployment"
git push heroku main
```

### Railway Deployment
1. Connect your GitHub repository to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically

### DigitalOcean/AWS/GCP
1. Set up a server with Python 3.11+
2. Clone your repository
3. Install dependencies
4. Set up environment variables
5. Use Gunicorn with a reverse proxy (Nginx)

## 📁 Project Structure

```
ai-lead-agent/
├── src/
│   ├── main.py                 # Main Flask application
│   ├── models/
│   │   ├── user.py            # User model and authentication
│   │   ├── lead.py            # Lead generation model
│   │   └── subscription.py    # Subscription management
│   ├── routes/
│   │   ├── user.py            # User authentication routes
│   │   └── leads.py           # Lead generation routes
│   └── database/
│       └── app.db             # SQLite database (auto-created)
├── templates/
│   ├── base.html              # Base template
│   ├── index.html             # Landing page
│   ├── pricing.html           # Pricing page
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── dashboard.html         # User dashboard
│   ├── generate.html          # Lead generation form
│   └── history.html           # Lead history
├── static/
│   ├── css/                   # Custom stylesheets
│   └── js/                    # Custom JavaScript
├── requirements.txt           # Python dependencies
├── Procfile                   # Heroku deployment config
└── README.md                  # This file
```

## 🔑 API Endpoints

### Authentication
- `POST /api/user/register` - User registration
- `POST /api/user/login` - User login
- `POST /api/user/logout` - User logout
- `GET /api/user/profile` - Get user profile
- `GET /api/user/subscription-status` - Get subscription status

### Lead Generation
- `POST /api/leads/generate` - Generate new leads
- `GET /api/leads/history` - Get lead history
- `GET /api/leads/download-pdf/<lead_id>` - Download PDF report
- `GET /api/leads/stats` - Get lead statistics

### Payments
- `POST /paddle/webhook` - Paddle webhook handler
- `GET /api/plans` - Get subscription plans

## 💳 Subscription Plans

| Plan | Price | Monthly Leads | Features |
|------|-------|---------------|----------|
| Basic | $9/month | 50 leads | Basic lead generation, PDF reports, Email support |
| Professional | $19/month | 150 leads | Advanced lead generation, Priority support, Custom templates |
| Enterprise | $29/month | 500 leads | Unlimited leads, Premium support, API access, Custom branding |

## 🔒 Security Features

- Password hashing with SHA-256
- Session-based authentication
- CORS protection
- SQL injection prevention
- Input validation and sanitization
- Secure payment processing via Paddle

## 🐛 Troubleshooting

### Common Issues

1. **Database not created**: Make sure you have write permissions in the `src/database/` directory
2. **Groq API errors**: Verify your API key is correct and you have sufficient credits
3. **Payment webhook issues**: Ensure your webhook URL is publicly accessible and uses HTTPS
4. **PDF generation fails**: Check that you have sufficient disk space and write permissions

### Logs
Check application logs for detailed error information:
```bash
tail -f logs/app.log  # If logging is configured
```

## 📞 Support

For technical support or questions:
- Check the troubleshooting section above
- Review the Groq API documentation
- Check Paddle integration guides
- Contact support if issues persist

## 📄 License

This project is proprietary software. All rights reserved.

## 🔄 Updates

To update the application:
1. Backup your database
2. Pull the latest changes
3. Install any new dependencies
4. Restart the application

---

**Ready to deploy!** This application is production-ready and can be deployed immediately to any cloud platform that supports Python/Flask applications.

