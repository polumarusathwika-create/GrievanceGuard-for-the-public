import numpy as np
import re
from datetime import datetime, timedelta

class AIService:
    def __init__(self):
        print("AI Service initialized (Simplified Mode)")
        # No complex models needed
    
    def get_embedding(self, text):
        """Simplified: Return a dummy embedding"""
        return np.zeros(384)
    
    def classify_text(self, text, candidate_labels):
        """Simple rule-based classification"""
        text_lower = text.lower()
        
        # Simple keyword matching for categories
        category_keywords = {
            'Road': ['road', 'street', 'pothole', 'footpath', 'sidewalk', 'speed breaker'],
            'Water': ['water', 'pipe', 'leak', 'supply', 'drainage', 'sewage', 'flood'],
            'Electricity': ['electric', 'power', 'light', 'wire', 'pole', 'voltage', 'current'],
            'Sanitation': ['garbage', 'waste', 'clean', 'sweep', 'dump', 'bin', 'trash'],
            'Healthcare': ['hospital', 'health', 'clinic', 'doctor', 'medicine', 'ambulance'],
            'Education': ['school', 'college', 'education', 'student', 'teacher', 'class']
        }
        
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return category
        
        return 'Other'
    
    def assign_priority(self, text):
        """Rule-based priority assignment"""
        text_lower = text.lower()
        
        # High priority keywords (emergency situations)
        high_keywords = [
            'accident', 'emergency', 'critical', 'urgent', 'danger', 
            'stuck', 'trapped', 'bleeding', 'fire', 'collapse', 'death',
            'heart attack', 'stroke', 'unconscious', 'severe', 'critical',
            'burst', 'flood', 'shock', 'electrocution'
        ]
        
        # Medium priority keywords
        medium_keywords = [
            'broken', 'damage', 'leakage', 'stagnant', 'not working',
            'issue', 'problem', 'repair', 'fix', 'water', 'electricity',
            'crack', 'spoiled', 'dirty', 'smell', 'stink'
        ]
        
        # Check for high priority
        for keyword in high_keywords:
            if keyword in text_lower:
                return 'High'
        
        # Check for medium priority
        for keyword in medium_keywords:
            if keyword in text_lower:
                return 'Medium'
        
        return 'Low'
    
    def analyze_sentiment(self, text):
        """Simple sentiment analysis based on keywords"""
        text_lower = text.lower()
        
        # Positive words
        positive_words = ['good', 'great', 'excellent', 'happy', 'satisfied', 'thanks', 'thank you']
        # Negative words
        negative_words = ['bad', 'worst', 'terrible', 'awful', 'angry', 'frustrated', 'useless', 'hopeless']
        
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if neg_count > pos_count:
            return {'label': 'NEGATIVE', 'score': 0.8}
        elif pos_count > neg_count:
            return {'label': 'POSITIVE', 'score': 0.8}
        else:
            return {'label': 'NEUTRAL', 'score': 0.5}
    
    def find_duplicates(self, text, ComplaintModel, threshold=0.7):
        """Simple duplicate detection using keyword matching"""
        try:
            from database.db import Complaint
            from sqlalchemy import or_
            
            text_lower = text.lower()
            words = set(text_lower.split())
            
            # Get recent complaints
            recent_date = datetime.now() - timedelta(days=7)
            recent_complaints = ComplaintModel.query.filter(
                ComplaintModel.created_at >= recent_date
            ).all()
            
            duplicates = []
            for complaint in recent_complaints:
                if complaint.description:
                    complaint_text = complaint.description.lower()
                    complaint_words = set(complaint_text.split())
                    
                    # Calculate word overlap
                    if len(words) > 0 and len(complaint_words) > 0:
                        common_words = words.intersection(complaint_words)
                        similarity = len(common_words) / max(len(words), len(complaint_words))
                        
                        if similarity > threshold:
                            duplicates.append(complaint)
            
            return duplicates
        except Exception as e:
            print(f"Error finding duplicates: {e}")
            return []