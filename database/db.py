from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship
    complaints = db.relationship('Complaint', backref='user', lazy=True)
    
    def __repr__(self):
        return f'<User {self.mobile}>'

class Complaint(db.Model):
    __tablename__ = 'complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(20), unique=True, default=lambda: str(uuid.uuid4())[:8].upper())
    
    # Complaint Details
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    department = db.Column(db.String(100))
    category = db.Column(db.String(50))
    priority = db.Column(db.String(20), default='Medium')
    
    # Address Field (NEW)
    address = db.Column(db.Text)  # Stores address as JSON string
    
    # Location
    location = db.Column(db.String(200))  # Optional GPS coordinates
    
    # Status
    status = db.Column(db.String(50), default='Pending')
    assigned_to = db.Column(db.String(100))
    
    # AI generated fields
    sentiment_score = db.Column(db.Float)
    sentiment_label = db.Column(db.String(20))
    is_duplicate = db.Column(db.Boolean, default=False)
    duplicate_of = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=True)
    duplicate_count = db.Column(db.Integer, default=0)
    embedding = db.Column(db.LargeBinary)  # Store vector embeddings
    
    # Metadata
    attachment_path = db.Column(db.String(500))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    resolved_at = db.Column(db.DateTime)
    
    # Relationship for duplicates
    duplicates = db.relationship('Complaint', 
                               remote_side=[id],
                               backref='original_complaint',
                               foreign_keys=[duplicate_of])
    
    def __repr__(self):
        return f'<Complaint {self.tracking_id}>'
    
    def to_dict(self):
        """Convert complaint to dictionary"""
        return {
            'id': self.tracking_id,
            'title': self.title,
            'description': self.description,
            'department': self.department,
            'category': self.category,
            'priority': self.priority,
            'address': self.address,
            'location': self.location,
            'status': self.status,
            'assigned_to': self.assigned_to,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'is_duplicate': self.is_duplicate,
            'duplicate_count': self.duplicate_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
            'resolved_at': self.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if self.resolved_at else None
        }

class Admin(db.Model):
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(100))
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<Admin {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'department': self.department,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }