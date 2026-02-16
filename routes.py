import os
import stripe
import uuid
import json 
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import User, File
from analysis import process_file, get_preview, get_general_stats, analyze_data, check_data_health, generate_smart_narrative, generate_detailed_report
from datetime import datetime

# Stripe Configuration will be set in create_app

# Blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)
dashboard_bp = Blueprint('dashboard', __name__)

# --- AUTH ROUTES ---
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('auth.register'))
            
        new_user = User(email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('dashboard.index'))
        
    return render_template('auth.html', mode='register')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid email or password')
            
    return render_template('auth.html', mode='login')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

# --- MAIN ROUTES ---
@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/upgrade')
def upgrade():
    return render_template('pricing.html')

@main_bp.route('/set_language/<lang>')
def set_language(lang):
    if lang in ['ar', 'en']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('main.index'))

# --- DASHBOARD ROUTES ---
@dashboard_bp.route('/history')
@login_required
def history():
    user_files = File.query.filter_by(user_id=current_user.id).order_by(File.uploaded_at.desc()).all()
    return render_template('history.html', files=user_files)

@dashboard_bp.route('/dashboard')
@dashboard_bp.route('/dashboard/<int:file_id>')
@login_required
def index(file_id=None):
    # Get file: either specific ID (if owned by user) or latest
    if file_id:
        latest_file = File.query.filter_by(id=file_id, user_id=current_user.id).first()
        if not latest_file:
            flash('File not found or access denied', 'error')
            return redirect(url_for('dashboard.index'))
    else:
        latest_file = File.query.filter_by(user_id=current_user.id).order_by(File.uploaded_at.desc()).first()
    
    analysis_data = {}
    preview_data = {}
    general_stats = {}
    health_check = {}
    narrative = ""
    detailed_report = {}
    
    # DETERMINE REPORT LANGUAGE
    # Prioritize session lang, default to English
    current_lang = session.get('lang', 'en')
    
    if latest_file:
        # Use cached analysis if available and valid
        try:
            full_results = get_or_create_analysis(latest_file, current_user.plan)
            if full_results:
                analysis_data = full_results.get('analysis', {})
                preview_data = full_results.get('preview', {})
                general_stats = full_results.get('general_stats', {})
                health_check = full_results.get('health_check', {})
                
                # Handle bilingual narrative
                narrative_obj = full_results.get('narrative', {})
                if isinstance(narrative_obj, dict):
                    # New bilingual format
                    narrative = narrative_obj.get(current_lang, narrative_obj.get('en', ''))
                else:
                    # Legacy string format (fallback)
                    narrative = narrative_obj
                
                # Retrieve the full report object (which contains both EN and AR)
                full_report_obj = full_results.get('detailed_report', {})
                
                # Select the specific language version for display
                # If the key exists, use it; otherwise fallback to 'en'
                if full_report_obj and current_lang in full_report_obj:
                    detailed_report = full_report_obj[current_lang]
                elif full_report_obj and 'en' in full_report_obj:
                    detailed_report = full_report_obj['en'] # Fallback
                
                
        except Exception as e:
            print(f"Error loading dashboard: {e}")
            flash("Error loading analysis data.", "error")
            
    return render_template('dashboard.html', 
                           file=latest_file, 
                           analysis=analysis_data, 
                           preview=preview_data,
                           general_stats=general_stats,
                           health_check=health_check,
                           narrative=narrative,
                           detailed_report=detailed_report)

def get_or_create_analysis(file_record, user_plan):
    """
    Returns analysis dict. Uses cache if available and matches user plan.
    Otherwise generates fresh analysis and caches it.
    """
    # 1. Try to load from cache
    if file_record.analysis_data:
        try:
            cached_obj = json.loads(file_record.analysis_data)
            # Check if valid for current plan
            # If (cached is 'paid' and user is 'paid') -> OK
            # If (cached is 'free' and user is 'free') -> OK
            # Use fresh generation if we want to ensure detailed_report is present in old caches (optional auto-refresh logic)
            if cached_obj.get('generated_for_plan') == user_plan and 'detailed_report' in cached_obj['data']:
                return cached_obj['data']
        except Exception as e:
            print(f"Cache read error: {e}")
    
    # 2. Generate Fresh
    print(f"Generating fresh analysis for {file_record.filename} (Plan: {user_plan})")
    df = process_file(file_record.filepath)
    if df is None:
        return None
        
    full_data = {
        'preview': get_preview(df),
        'general_stats': get_general_stats(df),
        'analysis': analyze_data(df, user_plan),
        'health_check': check_data_health(df),
        'narrative': generate_smart_narrative(df),
        'detailed_report': generate_detailed_report(df) # returns dictionary with {'en':..., 'ar':...}
    }
    
    # 3. Save to Cache
    try:
        cache_payload = {
            'generated_for_plan': user_plan,
            'data': full_data
        }
        file_record.analysis_data = json.dumps(cache_payload)
        db.session.commit()
    except Exception as e:
        print(f"Cache write error: {e}")
        
    return full_data

def cleanup_old_files(user_id, limit=5):
    """
    Keeps only the latest 'limit' files for a user and deletes the rest.
    """
    try:
        # Get all files for user, ordered request newest first
        files = File.query.filter_by(user_id=user_id).order_by(File.uploaded_at.desc()).all()
        
        if len(files) > limit:
            files_to_delete = files[limit:] # Keep first 'limit', delete the rest
            
            for file_record in files_to_delete:
                # Remove from Disk
                if os.path.exists(file_record.filepath):
                    os.remove(file_record.filepath)
                    
                # Remove from DB
                db.session.delete(file_record)
            
            db.session.commit()
    except Exception as e:
        print(f"Error cleaning up files: {e}")

@dashboard_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
            
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
            
        if file and (file.filename.endswith('.csv') or file.filename.endswith('.xlsx')):
            original_filename = secure_filename(file.filename)
            # Generate unique filename to prevent overwrites
            unique_filename = f"{uuid.uuid4().hex}_{original_filename}"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            # Save info to DB
            new_file = File(user_id=current_user.id, filename=original_filename, filepath=filepath)
            db.session.add(new_file)
            db.session.commit()
            
            # Cleanup old files (Keep last 5)
            cleanup_old_files(current_user.id, limit=5)
            
            # Pre-calculate Analysis immediately
            get_or_create_analysis(new_file, current_user.plan)
            
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid file type. Please upload CSV or Excel.')
            
    return render_template('dashboard.html', mode='upload', file=None, analysis={}, preview={}, general_stats={})

@dashboard_bp.route('/checkout')
@login_required
def checkout():
    # Dedicated checkout page before Stripe redirect
    return render_template('checkout.html')

@dashboard_bp.route('/create-checkout-session', methods=['POST'])
@login_required
def create_checkout_session():
    # If Simulation Mode is ON, bypass real Stripe call
    if current_app.config.get('STRIPE_SIMULATION_MODE'):
        print("DEBUG: SIMULATION MODE ACTIVE. Bypassing Stripe.")
        # In simulation, we just redirect to success directly or show a mock success UI
        # For a better experience, we can redirect to a route that handles the "mock" success
        return redirect(url_for('dashboard.payment_success'))

    stripe.api_key = current_app.config.get('STRIPE_API_KEY')
    print(f"DEBUG: Attempting to create Stripe session with key: {stripe.api_key[:5]}...")
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'], # Reverting to card to ensure stability, paypal can be added once card works
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Pro Plan Subscription',
                        'description': 'Access to advanced analytics and revenue data.',
                    },
                    'unit_amount': 8000, # $80.00
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=url_for('dashboard.payment_success', _external=True) + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=url_for('dashboard.payment_cancel', _external=True),
        )
        print(f"DEBUG: Session created successfully. Redirecting to {checkout_session.url}")
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        print(f"DEBUG: Stripe Error: {str(e)}")
        flash(f'Error creating checkout session: {str(e)}', 'error')
        return redirect(url_for('dashboard.checkout')) # Redirect back to checkout instead of dashboard

@dashboard_bp.route('/payment/success')
@login_required
def payment_success():
    # Check if in simulation mode
    if current_app.config.get('STRIPE_SIMULATION_MODE'):
        current_user.plan = 'paid'
        db.session.commit()
        flash('Simulation: Account upgraded successfully!', 'success')
        return render_template('success.html')

    # Get session_id from query params
    session_id = request.args.get('session_id')
    
    if not session_id:
        flash('Error: No payment session found.', 'error')
        return redirect(url_for('dashboard.index'))
        
    try:
        # Verify session with Stripe
        checkout_session = stripe.checkout.Session.retrieve(session_id)
        
        if checkout_session.payment_status == 'paid':
            current_user.plan = 'paid'
            db.session.commit()
            return render_template('success.html')
        else:
            flash('Payment not completed.', 'warning')
            return redirect(url_for('dashboard.index'))
            
    except Exception as e:
        print(f"Stripe Verification Error: {e}")
        flash('Error verifying payment.', 'error')
        return redirect(url_for('dashboard.index'))

@dashboard_bp.route('/payment/cancel')
@login_required
def payment_cancel():
    flash('Payment cancelled.', 'info')
    return redirect(url_for('dashboard.index'))
