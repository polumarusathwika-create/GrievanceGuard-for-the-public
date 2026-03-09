from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import hashlib
import uuid
import json
from werkzeug.utils import secure_filename
from models.ai_models import AIService
from database.db import db, Complaint, User, Admin

app = Flask(__name__)
CORS(app, supports_credentials=True)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grievance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
db.init_app(app)
ai_service = AIService()

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Create tables
with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(
            username='admin',
            password=hashlib.sha256('admin123'.encode()).hexdigest(),
            email='admin@example.com',
            department='Administration'
        )
        db.session.add(admin)
        db.session.commit()
        print("Default admin created - Username: admin, Password: admin123")

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy', 
        'message': 'Server is running',
        'timestamp': datetime.now().isoformat()
    })

# Citizen Routes
@app.route('/api/complaint/submit', methods=['POST'])
def submit_complaint():
    try:
        data = request.form
        files = request.files
        
        # Get user or create new
        mobile = data.get('mobile')
        name = data.get('name', 'Anonymous')
        email = data.get('email', '')
        
        if not mobile:
            return jsonify({'success': False, 'error': 'Mobile number is required'}), 400
        
        user = User.query.filter_by(mobile=mobile).first()
        
        if not user:
            user = User(
                mobile=mobile,
                name=name,
                email=email,
                created_at=datetime.now()
            )
            db.session.add(user)
            db.session.commit()
        else:
            # Update user info if provided
            if name and name != 'Anonymous':
                user.name = name
            if email:
                user.email = email
            db.session.commit()
        
        # Get complaint details
        title = data.get('title')
        description = data.get('description')
        department = data.get('department', 'Other')
        location = data.get('location', '')
        
        # Get address data (NEW)
        address_data = data.get('address')
        address_json = None
        if address_data:
            try:
                # Validate that it's proper JSON
                address_obj = json.loads(address_data)
                address_json = json.dumps(address_obj)  # Store as JSON string
                print(f"Address received: {address_obj}")
            except json.JSONDecodeError as e:
                print(f"Error parsing address: {e}")
                address_json = address_data  # Store as is if not JSON
        
        # AI Processing
        print("Running AI analysis...")
        
        # 1. Category Classification
        categories = ['Road', 'Water', 'Electricity', 'Sanitation', 'Healthcare', 'Education', 'Other']
        category = ai_service.classify_text(description, categories)
        print(f"Category: {category}")
        
        # 2. Priority Assignment
        priority = ai_service.assign_priority(description)
        print(f"Priority: {priority}")
        
        # 3. Sentiment Analysis
        sentiment = ai_service.analyze_sentiment(description)
        print(f"Sentiment: {sentiment}")
        
        # 4. Duplicate Detection
        similar_complaints = ai_service.find_duplicates(description, Complaint)
        is_duplicate = len(similar_complaints) > 0
        duplicate_of = similar_complaints[0].id if similar_complaints else None
        
        # Generate embedding for future duplicate detection
        embedding = ai_service.get_embedding(description)
        
        # Handle file upload
        attachment_path = None
        if 'attachment' in files:
            file = files['attachment']
            if file and file.filename:
                filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                attachment_path = file_path
        
        # Create complaint with address field
        complaint = Complaint(
            title=title,
            description=description,
            department=department,
            category=category,
            priority=priority,
            address=address_json,  # NEW: Store address
            location=location,
            status='Pending',
            sentiment_score=sentiment['score'],
            sentiment_label=sentiment['label'],
            is_duplicate=is_duplicate,
            duplicate_of=duplicate_of,
            attachment_path=attachment_path,
            user_id=user.id,
            embedding=embedding.tobytes() if embedding is not None else None,
            created_at=datetime.now()
        )
        
        db.session.add(complaint)
        db.session.commit()
        
        # If duplicate found, increment count on original complaint
        if is_duplicate and duplicate_of:
            original = Complaint.query.get(duplicate_of)
            if original:
                original.duplicate_count += 1
                db.session.commit()
        
        return jsonify({
            'success': True,
            'complaint_id': complaint.id,
            'tracking_id': complaint.tracking_id,
            'category': category,
            'priority': priority,
            'is_duplicate': is_duplicate
        }), 201
        
    except Exception as e:
        print(f"Error in submit_complaint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/complaint/track/<tracking_id>', methods=['GET'])
def track_complaint(tracking_id):
    try:
        complaint = Complaint.query.filter_by(tracking_id=tracking_id).first()
        
        if not complaint:
            return jsonify({'success': False, 'error': 'Complaint not found'}), 404
        
        # Get user info
        user = User.query.get(complaint.user_id)
        
        # Parse address if exists (NEW)
        address = None
        if complaint.address:
            try:
                address = json.loads(complaint.address)
            except:
                address = complaint.address
        
        return jsonify({
            'success': True,
            'complaint': {
                'id': complaint.tracking_id,
                'name': user.name if user else None,
                'mobile': user.mobile if user else None,
                'email': user.email if user else None,
                'title': complaint.title,
                'description': complaint.description,
                'status': complaint.status,
                'priority': complaint.priority,
                'category': complaint.category,
                'department': complaint.department,
                'address': address,  # NEW: Include address
                'location': complaint.location,
                'created_at': complaint.created_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.created_at else None,
                'updated_at': complaint.updated_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.updated_at else None,
                'resolved_at': complaint.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.resolved_at else None,
                'sentiment': complaint.sentiment_label,
                'is_duplicate': complaint.is_duplicate,
                'duplicate_count': complaint.duplicate_count
            }
        }), 200
        
    except Exception as e:
        print(f"Error in track_complaint: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Admin Routes
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password required'}), 400
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        admin = Admin.query.filter_by(username=username, password=hashed_password).first()
        
        if admin:
            session['admin_id'] = admin.id
            return jsonify({
                'success': True,
                'admin': {
                    'id': admin.id,
                    'username': admin.username,
                    'email': admin.email,
                    'department': admin.department
                }
            }), 200
        else:
            return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
            
    except Exception as e:
        print(f"Error in admin_login: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    session.pop('admin_id', None)
    return jsonify({'success': True, 'message': 'Logged out successfully'}), 200

@app.route('/api/admin/dashboard/stats', methods=['GET'])
def admin_stats():
    try:
        # Check if admin is logged in (uncomment for production)
        # if 'admin_id' not in session:
        #     return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        
        total_complaints = Complaint.query.count()
        pending_complaints = Complaint.query.filter_by(status='Pending').count()
        in_progress = Complaint.query.filter_by(status='In Progress').count()
        resolved = Complaint.query.filter_by(status='Resolved').count()
        
        # Priority distribution
        high_priority = Complaint.query.filter_by(priority='High').count()
        medium_priority = Complaint.query.filter_by(priority='Medium').count()
        low_priority = Complaint.query.filter_by(priority='Low').count()
        
        # Department wise
        departments = db.session.query(
            Complaint.department, 
            db.func.count(Complaint.id)
        ).group_by(Complaint.department).all()
        
        # Recent complaints
        recent_complaints = Complaint.query.order_by(Complaint.created_at.desc()).limit(5).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total': total_complaints,
                'pending': pending_complaints,
                'in_progress': in_progress,
                'resolved': resolved,
                'priority': {
                    'high': high_priority,
                    'medium': medium_priority,
                    'low': low_priority
                },
                'departments': [{'name': dept[0], 'count': dept[1]} for dept in departments if dept[0]],
                'recent_complaints': [{
                    'id': c.tracking_id,
                    'title': c.title,
                    'status': c.status,
                    'priority': c.priority,
                    'created_at': c.created_at.strftime('%Y-%m-%d %H:%M') if c.created_at else None
                } for c in recent_complaints]
            }
        }), 200
        
    except Exception as e:
        print(f"Error in admin_stats: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/complaints', methods=['GET'])
def get_all_complaints():
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        priority = request.args.get('priority')
        search = request.args.get('search', '')
        
        # Build query
        query = Complaint.query
        
        if status:
            query = query.filter_by(status=status)
        if priority:
            query = query.filter_by(priority=priority)
        if search:
            query = query.filter(
                (Complaint.title.contains(search)) | 
                (Complaint.tracking_id.contains(search.upper()))
            )
        
        # Get paginated results
        complaints = query.order_by(Complaint.created_at.desc()).paginate(page=page, per_page=per_page)
        
        # Format response
        complaints_list = []
        for c in complaints.items:
            user = User.query.get(c.user_id)
            
            # Parse address (NEW)
            address_display = None
            if c.address:
                try:
                    addr = json.loads(c.address)
                    # Create a summary for display
                    address_display = f"{addr.get('city', '')}, {addr.get('district', '')}"
                except:
                    address_display = c.address
            
            complaints_list.append({
                'id': c.tracking_id,
                'name': user.name if user else 'N/A',
                'mobile': user.mobile if user else 'N/A',
                'email': user.email if user else 'N/A',
                'title': c.title,
                'description': c.description[:100] + '...' if len(c.description) > 100 else c.description,
                'status': c.status,
                'priority': c.priority,
                'category': c.category,
                'department': c.department,
                'address': c.address,  # Full address JSON
                'address_display': address_display,  # Summary for display
                'location': c.location,
                'created_at': c.created_at.strftime('%Y-%m-%d %H:%M') if c.created_at else None,
                'is_duplicate': c.is_duplicate,
                'duplicate_count': c.duplicate_count
            })
        
        return jsonify({
            'success': True,
            'complaints': complaints_list,
            'total_pages': complaints.pages,
            'current_page': complaints.page,
            'total': complaints.total,
            'per_page': complaints.per_page
        }), 200
        
    except Exception as e:
        print(f"Error in get_all_complaints: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/complaint/<tracking_id>', methods=['GET'])
def get_complaint_details(tracking_id):
    try:
        complaint = Complaint.query.filter_by(tracking_id=tracking_id).first()
        
        if not complaint:
            return jsonify({'success': False, 'error': 'Complaint not found'}), 404
        
        user = User.query.get(complaint.user_id)
        
        # Parse address
        address = None
        if complaint.address:
            try:
                address = json.loads(complaint.address)
            except:
                address = complaint.address
        
        return jsonify({
            'success': True,
            'complaint': {
                'id': complaint.tracking_id,
                'name': user.name if user else None,
                'mobile': user.mobile if user else None,
                'email': user.email if user else None,
                'title': complaint.title,
                'description': complaint.description,
                'status': complaint.status,
                'priority': complaint.priority,
                'category': complaint.category,
                'department': complaint.department,
                'address': address,
                'location': complaint.location,
                'created_at': complaint.created_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.created_at else None,
                'updated_at': complaint.updated_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.updated_at else None,
                'resolved_at': complaint.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if complaint.resolved_at else None,
                'attachment': complaint.attachment_path,
                'sentiment': complaint.sentiment_label,
                'sentiment_score': complaint.sentiment_score,
                'is_duplicate': complaint.is_duplicate,
                'duplicate_of': complaint.duplicate_of,
                'duplicate_count': complaint.duplicate_count
            }
        }), 200
        
    except Exception as e:
        print(f"Error in get_complaint_details: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/complaint/<tracking_id>/update', methods=['PUT'])
def update_complaint(tracking_id):
    try:
        complaint = Complaint.query.filter_by(tracking_id=tracking_id).first()
        
        if not complaint:
            return jsonify({'success': False, 'error': 'Complaint not found'}), 404
        
        data = request.json
        old_status = complaint.status
        complaint.status = data.get('status', complaint.status)
        complaint.assigned_to = data.get('assigned_to', complaint.assigned_to)
        complaint.updated_at = datetime.now()
        
        # If status changed to Resolved, set resolved_at
        if complaint.status == 'Resolved' and old_status != 'Resolved':
            complaint.resolved_at = datetime.now()
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Complaint updated successfully',
            'complaint': {
                'id': complaint.tracking_id,
                'status': complaint.status,
                'updated_at': complaint.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            }
        }), 200
        
    except Exception as e:
        print(f"Error in update_complaint: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/complaint/<tracking_id>/delete', methods=['DELETE'])
def delete_complaint(tracking_id):
    try:
        complaint = Complaint.query.filter_by(tracking_id=tracking_id).first()
        
        if not complaint:
            return jsonify({'success': False, 'error': 'Complaint not found'}), 404
        
        db.session.delete(complaint)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Complaint deleted successfully'}), 200
        
    except Exception as e:
        print(f"Error in delete_complaint: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# User routes
@app.route('/api/user/<mobile>/complaints', methods=['GET'])
def get_user_complaints(mobile):
    try:
        user = User.query.filter_by(mobile=mobile).first()
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        complaints = Complaint.query.filter_by(user_id=user.id).order_by(Complaint.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'complaints': [{
                'id': c.tracking_id,
                'title': c.title,
                'status': c.status,
                'priority': c.priority,
                'created_at': c.created_at.strftime('%Y-%m-%d %H:%M') if c.created_at else None
            } for c in complaints]
        }), 200
        
    except Exception as e:
        print(f"Error in get_user_complaints: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5129)