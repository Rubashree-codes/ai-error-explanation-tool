from flask import render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from app import app, db
from models import User, CodeHistory
from ai_analysis import analyze_code_with_ai
from code_analyzer import analyze_python_code, generate_flowchart
from flowchart_generator import generate_visual_flowchart
import tempfile
import os
import json

@app.route('/')
def home():
    """Home page with welcome message and navigation options"""
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'error')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('auth/register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('auth/register.html')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return render_template('auth/register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return render_template('auth/register.html')
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            app.logger.error(f"Registration error: {e}")
    
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if not username or not password:
            flash('Please enter both username and password!', 'error')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('debug'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out successfully!', 'info')
    return redirect(url_for('home'))

@app.route('/debug')
def debug():
    """Main debugging page with code editor"""
    # Get code history for logged-in users
    history = []
    if current_user.is_authenticated:
        history = CodeHistory.query.filter_by(user_id=current_user.id).order_by(CodeHistory.created_at.desc()).limit(10).all()
    
    return render_template('debug.html', history=history)

@app.route('/analyze_code', methods=['POST'])
def analyze_code():
    """Analyze Python code and return results"""
    try:
        data = request.get_json()
        code = data.get('code', '').strip()
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Analyze the code
        syntax_result = analyze_python_code(code)
        
        if syntax_result['has_errors']:
            # Code has errors - get AI analysis for debugging
            ai_result = analyze_code_with_ai(code, syntax_result['error_details'])
            
            result = {
                'has_errors': True,
                'error_message': syntax_result['error_details']['message'],
                'line_number': syntax_result['error_details']['line_number'],
                'explanation': ai_result.get('explanation', 'Error analysis unavailable'),
                'suggested_fix': ai_result.get('suggested_fix', 'No suggestion available'),
                'helpful_urls': ai_result.get('helpful_urls', [])
            }
        else:
            # Code is valid - generate flowchart
            flowchart = generate_flowchart(code)
            
            result = {
                'has_errors': False,
                'flowchart': flowchart,
                'message': 'Code analysis completed successfully!'
            }
        
        # Save to history if user is logged in
        if current_user.is_authenticated:
            try:
                lines_count = len(code.split('\n'))
                history_entry = CodeHistory(
                    user_id=current_user.id,
                    code=code,
                    title=f"Debug Session - {lines_count} lines",
                    has_errors=result['has_errors'],
                    error_analysis=result.get('explanation') if result['has_errors'] else None,
                    flowchart_data=json.dumps(result.get('flowchart')) if not result['has_errors'] else None
                )
                db.session.add(history_entry)
                db.session.commit()
                result['history_id'] = history_entry.id
            except Exception as e:
                app.logger.error(f"Error saving to history: {e}")
                db.session.rollback()
        
        return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"Error in analyze_code: {e}")
        return jsonify({'error': 'An error occurred during code analysis'}), 500

@app.route('/download_flowchart/<format_type>')
def download_flowchart(format_type):
    """Download flowchart as PNG or JPG"""
    try:
        # Get flowchart data from request args or session
        flowchart_data = request.args.get('data')
        if not flowchart_data:
            return jsonify({'error': 'No flowchart data provided'}), 400
        
        # Parse flowchart data
        try:
            flowchart_info = json.loads(flowchart_data)
        except json.JSONDecodeError:
            return jsonify({'error': 'Invalid flowchart data'}), 400
        
        # Generate visual flowchart
        if format_type.lower() not in ['png', 'jpg', 'jpeg']:
            return jsonify({'error': 'Invalid format. Use PNG or JPG'}), 400
        
        # Create temporary file
        temp_file = generate_visual_flowchart(flowchart_info, format_type.lower())
        
        if not temp_file:
            return jsonify({'error': 'Failed to generate flowchart image'}), 500
        
        # Send file and clean up
        def remove_file(response):
            try:
                os.remove(temp_file)
            except Exception:
                pass
            return response
        
        mimetype = 'image/png' if format_type.lower() == 'png' else 'image/jpeg'
        filename = f"flowchart.{format_type.lower()}"
        
        response = send_file(
            temp_file,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
        
        # Register cleanup function
        response.call_on_close(lambda: remove_file(response))
        
        return response
        
    except Exception as e:
        app.logger.error(f"Error in download_flowchart: {e}")
        return jsonify({'error': 'Failed to generate flowchart download'}), 500

@app.route('/load_history/<int:history_id>')
@login_required
def load_history(history_id):
    """Load code from history"""
    history_item = CodeHistory.query.filter_by(id=history_id, user_id=current_user.id).first()
    
    if not history_item:
        return jsonify({'error': 'History item not found'}), 404
    
    return jsonify({
        'code': history_item.code,
        'title': history_item.title,
        'has_errors': history_item.has_errors,
        'flowchart_data': history_item.flowchart_data,
        'created_at': history_item.created_at.strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/delete_history/<int:history_id>', methods=['POST'])
@login_required
def delete_history(history_id):
    """Delete code from history"""
    history_item = CodeHistory.query.filter_by(id=history_id, user_id=current_user.id).first()
    
    if not history_item:
        return jsonify({'error': 'History item not found'}), 404
    
    try:
        db.session.delete(history_item)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error deleting history: {e}")
        return jsonify({'error': 'Failed to delete history item'}), 500
