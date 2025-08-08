# Quick Deployment Guide

## 🚀 Instant Deployment Steps

### 1. Extract & Setup (2 minutes)
```bash
unzip ai-lead-agent-deployment.zip
cd ai-lead-agent
pip install -r requirements.txt
```

### 2. Configure Environment (1 minute)
```bash
cp .env.example .env
# Edit .env with your API keys:
# - GROQ_API_KEY (get from groq.com)
# - PADDLE_VENDOR_ID (get from paddle.com)
# - PADDLE_API_KEY (get from paddle.com)
```

### 3. Launch Application (30 seconds)
```bash
# Development
python src/main.py

# Production
gunicorn src.main:app --bind 0.0.0.0:5000
```

## 🌐 Cloud Deployment (1-Click)

### Heroku
```bash
heroku create your-app-name
heroku config:set GROQ_API_KEY=your_key
heroku config:set PADDLE_VENDOR_ID=your_vendor_id
heroku config:set PADDLE_API_KEY=your_api_key
git push heroku main
```

### Railway
1. Connect GitHub repo to Railway
2. Set environment variables
3. Deploy automatically

### DigitalOcean App Platform
1. Upload ZIP to GitHub
2. Connect to DigitalOcean
3. Set environment variables
4. Deploy

## 🔑 Required API Keys

### Groq AI (Free tier available)
1. Visit [groq.com](https://groq.com)
2. Sign up for free account
3. Get API key from dashboard
4. Add to .env as GROQ_API_KEY

### Paddle Payments (Global support)
1. Visit [paddle.com](https://paddle.com)
2. Create merchant account
3. Set up subscription plans:
   - Basic: $9/month
   - Professional: $19/month  
   - Enterprise: $29/month
4. Get Vendor ID and API key
5. Add to .env

## ✅ Ready to Go!

Your AI Lead Agent is now ready for production use with:
- ✅ Global payment processing
- ✅ AI lead generation
- ✅ PDF report generation
- ✅ User management
- ✅ Subscription handling
- ✅ Mobile-responsive design

**Total setup time: ~5 minutes**

