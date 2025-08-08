from flask import Blueprint, request, jsonify, session, send_file, render_template
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from models.lead import Lead
from models.subscription import Subscription
import requests
import json
import re
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

leads_bp = Blueprint('leads', __name__)

# Configuration
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', 'your-groq-api-key-here')
GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions'

def generate_leads_with_groq(business_type, target_audience, location, budget_range):
    """Generate qualified leads using Groq API"""
    prompt = f"""
    Generate 10 highly qualified business leads for the following requirements:
    
    Business Type: {business_type}
    Target Audience: {target_audience}
    Location: {location}
    Budget Range: {budget_range}
    
    For each lead, provide:
    1. Company Name
    2. Contact Person Name
    3. Email Address (realistic format)
    4. Phone Number
    5. Company Size
    6. Industry
    7. Pain Points
    8. Potential Budget
    9. Decision Timeline
    10. Lead Score (1-10)
    
    Format the response as a JSON array with these fields for each lead:
    {{
        "company_name": "Company Name",
        "contact_person": "Contact Person",
        "email": "email@company.com",
        "phone": "+1-555-0000",
        "company_size": "50-100 employees",
        "industry": "Industry",
        "pain_points": "Pain points description",
        "potential_budget": "Budget range",
        "decision_timeline": "Timeline",
        "lead_score": 8
    }}
    
    Make sure all information is realistic and relevant to the business type and location.
    """
    
    headers = {
        'Authorization': f'Bearer {GROQ_API_KEY}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': 'mixtral-8x7b-32768',
        'messages': [
            {
                'role': 'system',
                'content': 'You are a professional lead generation expert. Generate realistic, high-quality business leads based on the given criteria. Always respond with valid JSON format.'
            },
            {
                'role': 'user',
                'content': prompt
            }
        ],
        'temperature': 0.7,
        'max_tokens': 4000
    }
    
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Try to extract JSON from the response
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            leads_data = json.loads(json_match.group())
            return leads_data
        else:
            # Fallback: parse the text response
            return parse_text_leads(content, business_type, target_audience, location, budget_range)
            
    except Exception as e:
        print(f"Error generating leads with Groq: {e}")
        return generate_fallback_leads(business_type, target_audience, location, budget_range)

def parse_text_leads(content, business_type, target_audience, location, budget_range):
    """Parse text response into structured lead data"""
    leads = []
    lines = content.split('\n')
    current_lead = {}
    
    for line in lines:
        line = line.strip()
        if 'Company Name:' in line or 'company_name' in line.lower():
            if current_lead:
                leads.append(current_lead)
            current_lead = {'company_name': line.split(':', 1)[1].strip() if ':' in line else f'Company {len(leads)+1}'}
        elif 'Contact Person:' in line or 'contact_person' in line.lower():
            current_lead['contact_person'] = line.split(':', 1)[1].strip() if ':' in line else f'Contact {len(leads)+1}'
        elif 'Email:' in line or 'email' in line.lower():
            current_lead['email'] = line.split(':', 1)[1].strip() if ':' in line else f'contact{len(leads)+1}@company.com'
        elif 'Phone:' in line or 'phone' in line.lower():
            current_lead['phone'] = line.split(':', 1)[1].strip() if ':' in line else f'+1-555-{1000+len(leads)}'
        elif 'Industry:' in line or 'industry' in line.lower():
            current_lead['industry'] = line.split(':', 1)[1].strip() if ':' in line else business_type
        elif 'Lead Score:' in line or 'lead_score' in line.lower():
            score_text = line.split(':', 1)[1].strip() if ':' in line else '8'
            current_lead['lead_score'] = int(re.search(r'\d+', score_text).group()) if re.search(r'\d+', score_text) else 8
    
    if current_lead:
        leads.append(current_lead)
    
    # Fill in missing fields
    for i, lead in enumerate(leads):
        lead.setdefault('company_name', f'Company {i+1}')
        lead.setdefault('contact_person', f'Contact Person {i+1}')
        lead.setdefault('email', f'contact{i+1}@company{i+1}.com')
        lead.setdefault('phone', f'+1-555-{1000+i}')
        lead.setdefault('company_size', '50-100 employees')
        lead.setdefault('industry', business_type)
        lead.setdefault('pain_points', 'Looking for growth solutions')
        lead.setdefault('potential_budget', budget_range)
        lead.setdefault('decision_timeline', '3-6 months')
        lead.setdefault('lead_score', 8)
    
    return leads[:10]  # Return max 10 leads

def generate_fallback_leads(business_type, target_audience, location, budget_range):
    """Generate fallback leads if API fails"""
    return [
        {
            'company_name': f'{business_type} Solutions {i+1}',
            'contact_person': f'Manager {i+1}',
            'email': f'contact{i+1}@{business_type.lower().replace(" ", "")}solutions{i+1}.com',
            'phone': f'+1-555-{1000+i}',
            'company_size': '50-100 employees',
            'industry': business_type,
            'pain_points': f'Looking for {target_audience} solutions',
            'potential_budget': budget_range,
            'decision_timeline': '3-6 months',
            'lead_score': 7 + (i % 3)
        } for i in range(10)
    ]

def generate_pdf_report(leads_data, business_info):
    """Generate PDF report for leads"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.darkblue,
        alignment=1  # Center alignment
    )
    story.append(Paragraph("Qualified Leads Report", title_style))
    story.append(Spacer(1, 20))
    
    # Business Information
    story.append(Paragraph("Business Requirements:", styles['Heading2']))
    business_table_data = [
        ['Business Type:', business_info.get('business_type', 'N/A')],
        ['Target Audience:', business_info.get('target_audience', 'N/A')],
        ['Location:', business_info.get('location', 'N/A')],
        ['Budget Range:', business_info.get('budget_range', 'N/A')],
        ['Generated On:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Total Leads:', str(len(leads_data))]
    ]
    
    business_table = Table(business_table_data, colWidths=[2*inch, 4*inch])
    business_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(business_table)
    story.append(Spacer(1, 30))
    
    # Leads Table
    story.append(Paragraph("Generated Leads:", styles['Heading2']))
    
    # Table headers
    headers = ['Company', 'Contact', 'Email', 'Phone', 'Industry', 'Score']
    table_data = [headers]
    
    # Add lead data
    for lead in leads_data:
        row = [
            lead.get('company_name', 'N/A')[:20],  # Truncate long names
            lead.get('contact_person', 'N/A')[:15],
            lead.get('email', 'N/A')[:25],
            lead.get('phone', 'N/A'),
            lead.get('industry', 'N/A')[:15],
            str(lead.get('lead_score', 'N/A'))
        ]
        table_data.append(row)
    
    # Create table
    leads_table = Table(table_data, colWidths=[1.2*inch, 1.1*inch, 1.8*inch, 1*inch, 1*inch, 0.5*inch])
    leads_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    story.append(leads_table)
    story.append(Spacer(1, 20))
    
    # Detailed leads information
    story.append(Paragraph("Detailed Lead Information:", styles['Heading2']))
    
    for i, lead in enumerate(leads_data, 1):
        story.append(Paragraph(f"Lead #{i}: {lead.get('company_name', 'N/A')}", styles['Heading3']))
        
        detail_data = [
            ['Contact Person:', lead.get('contact_person', 'N/A')],
            ['Email:', lead.get('email', 'N/A')],
            ['Phone:', lead.get('phone', 'N/A')],
            ['Company Size:', lead.get('company_size', 'N/A')],
            ['Industry:', lead.get('industry', 'N/A')],
            ['Pain Points:', lead.get('pain_points', 'N/A')],
            ['Potential Budget:', lead.get('potential_budget', 'N/A')],
            ['Decision Timeline:', lead.get('decision_timeline', 'N/A')],
            ['Lead Score:', f"{lead.get('lead_score', 'N/A')}/10"]
        ]
        
        detail_table = Table(detail_data, colWidths=[1.5*inch, 4.5*inch])
        detail_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(detail_table)
        story.append(Spacer(1, 15))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

@leads_bp.route('/generate', methods=['GET', 'POST'])
def generate_leads():
    if request.method == 'GET':
        return render_template('generate_leads.html')
    
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get user and check subscription
        user = User.find_by_id(session['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if not user.can_generate_leads():
            return jsonify({
                'error': 'Lead generation limit reached. Please upgrade your subscription.',
                'subscription_required': True
            }), 403
        
        # Get form data
        data = request.get_json() if request.is_json else request.form
        business_type = data.get('business_type')
        target_audience = data.get('target_audience')
        location = data.get('location')
        budget_range = data.get('budget_range')
        
        if not all([business_type, target_audience, location, budget_range]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Generate leads using Groq
        leads_data = generate_leads_with_groq(business_type, target_audience, location, budget_range)
        
        if not leads_data:
            return jsonify({'error': 'Failed to generate leads. Please try again.'}), 500
        
        # Save lead generation record
        lead_record = Lead(
            user_id=user.id,
            business_type=business_type,
            target_audience=target_audience,
            location=location,
            budget_range=budget_range,
            lead_data=leads_data
        )
        lead_id = lead_record.save()
        
        # Update user's lead count
        user.increment_leads_count()
        
        return jsonify({
            'message': 'Leads generated successfully',
            'lead_id': lead_id,
            'leads_count': len(leads_data),
            'leads_data': leads_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@leads_bp.route('/download-pdf/<int:lead_id>')
def download_pdf(lead_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get lead record
        lead_record = Lead.find_by_id(lead_id)
        if not lead_record or lead_record.user_id != session['user_id']:
            return jsonify({'error': 'Lead record not found'}), 404
        
        # Generate PDF
        business_info = {
            'business_type': lead_record.business_type,
            'target_audience': lead_record.target_audience,
            'location': lead_record.location,
            'budget_range': lead_record.budget_range
        }
        
        pdf_buffer = generate_pdf_report(lead_record.lead_data, business_info)
        
        # Save PDF path (optional)
        pdf_filename = f"leads_report_{lead_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=pdf_filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@leads_bp.route('/history')
def lead_history():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get user's lead history
        leads = Lead.find_by_user_id(session['user_id'], limit=50)
        
        leads_data = []
        for lead in leads:
            lead_dict = lead.to_dict()
            lead_dict['leads_count'] = len(lead.lead_data) if isinstance(lead.lead_data, list) else 1
            leads_data.append(lead_dict)
        
        if request.is_json:
            return jsonify({'leads': leads_data}), 200
        else:
            return render_template('lead_history.html', leads=leads_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@leads_bp.route('/stats')
def lead_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        user_id = session['user_id']
        
        # Get statistics
        total_leads = Lead.count_by_user_id(user_id)
        monthly_leads = Lead.count_by_user_id_this_month(user_id)
        
        # Get user info
        user = User.find_by_id(user_id)
        
        stats = {
            'total_leads_generated': total_leads,
            'monthly_leads_generated': monthly_leads,
            'subscription_plan': user.subscription_plan,
            'monthly_limit': user.monthly_limit,
            'remaining_leads': max(0, user.monthly_limit - monthly_leads) if user.monthly_limit > 0 else 'unlimited',
            'can_generate_leads': user.can_generate_leads()
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

