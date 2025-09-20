import tensorflow as tf
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os
import re
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class ToxicContentDetector:
    """ML model for detecting toxic content"""
    
    def __init__(self, model_path):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.max_length = 100
        
        # Toxic keywords for additional filtering
        self.toxic_keywords = {
            'cyberbullying': [
                'ugly', 'stupid', 'loser', 'hate', 'kill yourself', 'worthless',
                'pathetic', 'freak', 'weirdo', 'nobody likes you'
            ],
            'self_harm': [
                'cut myself', 'hurt myself', 'end it all', 'not worth living',
                'want to die', 'suicide', 'self harm', 'cutting'
            ],
            'predatory': [
                'meet up', 'send pics', 'nude', 'sexy', 'hot', 'beautiful',
                'special', 'mature for your age', 'keep this secret'
            ],
            'grooming': [
                'special friend', 'adult friend', 'trust me', 'our secret',
                'don\'t tell parents', 'age is just a number', 'mature'
            ]
        }
    
    def load_model(self):
        """Load the pre-trained toxic content detection model"""
        try:
            if os.path.exists(self.model_path):
                self.model = tf.keras.models.load_model(self.model_path)
                logger.info("Toxic content model loaded successfully")
            else:
                logger.warning("Toxic content model not found, using keyword-based detection")
        except Exception as e:
            logger.error(f"Error loading toxic content model: {e}")
    
    def preprocess_text(self, text):
        """Preprocess text for model input"""
        if not text:
            return ""
        
        # Clean text
        text = re.sub(r'[^a-zA-Z\s]', '', text.lower())
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def detect_toxic_content(self, text):
        """Detect toxic content in text"""
        if not text:
            return {'is_toxic': False, 'confidence': 0.0, 'categories': []}
        
        # Keyword-based detection
        detected_categories = []
        text_lower = text.lower()
        
        for category, keywords in self.toxic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_categories.append(category)
                    break
        
        # ML model prediction (if available)
        ml_confidence = 0.0
        if self.model:
            try:
                processed_text = self.preprocess_text(text)
                if processed_text:
                    # Simple tokenization for demo (in production, use proper tokenizer)
                    tokens = processed_text.split()[:self.max_length]
                    # Pad or truncate to max_length
                    padded_tokens = tokens + [''] * (self.max_length - len(tokens))
                    # Convert to numerical representation (simplified)
                    input_data = np.array([[hash(token) % 1000 for token in padded_tokens]])
                    ml_confidence = float(self.model.predict(input_data)[0][0])
            except Exception as e:
                logger.error(f"ML prediction error: {e}")
        
        # Combine keyword and ML results
        is_toxic = len(detected_categories) > 0 or ml_confidence > 0.5
        confidence = max(ml_confidence, 0.8 if detected_categories else 0.0)
        
        return {
            'is_toxic': is_toxic,
            'confidence': confidence,
            'categories': detected_categories,
            'ml_confidence': ml_confidence
        }

class BehavioralAnomalyDetector:
    """ML model for detecting behavioral anomalies"""
    
    def __init__(self, model_path):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'messages_per_hour', 'new_friends_count', 'unusual_hours_activity',
            'platform_switching_frequency', 'content_length_variance',
            'response_time_variance', 'emoji_usage_change', 'language_complexity'
        ]
    
    def load_model(self):
        """Load the anomaly detection model"""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                    self.model = model_data['model']
                    self.scaler = model_data['scaler']
                logger.info("Anomaly detection model loaded successfully")
            else:
                # Initialize with default model
                self.model = IsolationForest(contamination=0.1, random_state=42)
                logger.warning("Anomaly detection model not found, using default model")
        except Exception as e:
            logger.error(f"Error loading anomaly detection model: {e}")
            self.model = IsolationForest(contamination=0.1, random_state=42)
    
    def extract_features(self, activity_data):
        """Extract behavioral features from activity data"""
        features = {}
        
        # Calculate various behavioral metrics
        messages = activity_data.get('messages', [])
        friends = activity_data.get('friends', [])
        
        # Messages per hour
        if messages:
            time_span = (max(messages) - min(messages)).total_seconds() / 3600
            features['messages_per_hour'] = len(messages) / max(time_span, 1)
        else:
            features['messages_per_hour'] = 0
        
        # New friends count (last 24 hours)
        recent_friends = [f for f in friends if f.get('added_at') and 
                         datetime.now() - f['added_at'] < timedelta(days=1)]
        features['new_friends_count'] = len(recent_friends)
        
        # Unusual hours activity (10 PM - 6 AM)
        night_messages = [m for m in messages if m.hour >= 22 or m.hour <= 6]
        features['unusual_hours_activity'] = len(night_messages) / max(len(messages), 1)
        
        # Platform switching frequency
        platforms = activity_data.get('platforms', [])
        features['platform_switching_frequency'] = len(set(platforms)) / max(len(platforms), 1)
        
        # Content length variance
        content_lengths = [len(msg.get('content', '')) for msg in messages]
        features['content_length_variance'] = np.var(content_lengths) if content_lengths else 0
        
        # Response time variance (simplified)
        features['response_time_variance'] = 0.5  # Placeholder
        
        # Emoji usage change
        emoji_count = sum([msg.get('content', '').count('😀') for msg in messages])
        features['emoji_usage_change'] = emoji_count / max(len(messages), 1)
        
        # Language complexity (simplified)
        avg_word_length = np.mean([len(msg.get('content', '').split()) for msg in messages])
        features['language_complexity'] = avg_word_length if avg_word_length else 0
        
        return features
    
    def detect_anomaly(self, activity_data):
        """Detect behavioral anomalies"""
        try:
            features = self.extract_features(activity_data)
            feature_vector = np.array([features.get(name, 0) for name in self.feature_names]).reshape(1, -1)
            
            # Scale features
            scaled_features = self.scaler.fit_transform(feature_vector)
            
            # Predict anomaly
            anomaly_score = self.model.decision_function(scaled_features)[0]
            is_anomaly = self.model.predict(scaled_features)[0] == -1
            
            return {
                'is_anomaly': bool(is_anomaly),
                'anomaly_score': float(anomaly_score),
                'features': features
            }
        except Exception as e:
            logger.error(f"Anomaly detection error: {e}")
            return {
                'is_anomaly': False,
                'anomaly_score': 0.0,
                'features': {}
            }

class RiskScorer:
    """Combines ML models to calculate overall risk score"""
    
    def __init__(self, toxic_detector, anomaly_detector):
        self.toxic_detector = toxic_detector
        self.anomaly_detector = anomaly_detector
    
    def calculate_risk_score(self, text_content, activity_data):
        """Calculate overall risk score"""
        # Get toxic content detection results
        toxic_result = self.toxic_detector.detect_toxic_content(text_content)
        
        # Get anomaly detection results
        anomaly_result = self.anomaly_detector.detect_anomaly(activity_data)
        
        # Calculate weighted risk score
        toxic_weight = 0.6
        anomaly_weight = 0.4
        
        toxic_score = toxic_result['confidence'] if toxic_result['is_toxic'] else 0.0
        anomaly_score = abs(anomaly_result['anomaly_score']) if anomaly_result['is_anomaly'] else 0.0
        
        # Normalize anomaly score to 0-1 range
        anomaly_score = min(anomaly_score / 2.0, 1.0)  # Rough normalization
        
        overall_score = (toxic_score * toxic_weight) + (anomaly_score * anomaly_weight)
        
        # Determine risk level
        if overall_score >= 0.8:
            risk_level = 'high'
        elif overall_score >= 0.5:
            risk_level = 'medium'
        elif overall_score >= 0.3:
            risk_level = 'low'
        else:
            risk_level = 'minimal'
        
        return {
            'overall_score': float(overall_score),
            'risk_level': risk_level,
            'toxic_score': toxic_score,
            'anomaly_score': anomaly_score,
            'toxic_categories': toxic_result['categories'],
            'anomaly_features': anomaly_result['features'],
            'timestamp': datetime.now().isoformat()
        }

# Global instances
toxic_detector = None
anomaly_detector = None
risk_scorer = None

def init_ml_models(app):
    """Initialize ML models"""
    global toxic_detector, anomaly_detector, risk_scorer
    
    # Initialize toxic content detector
    toxic_detector = ToxicContentDetector(app.config['TOXIC_MODEL_PATH'])
    toxic_detector.load_model()
    
    # Initialize anomaly detector
    anomaly_detector = BehavioralAnomalyDetector(app.config['ANOMALY_MODEL_PATH'])
    anomaly_detector.load_model()
    
    # Initialize risk scorer
    risk_scorer = RiskScorer(toxic_detector, anomaly_detector)
    
    logger.info("ML models initialized successfully")

def get_risk_score(text_content, activity_data):
    """Get risk score for given content and activity"""
    if risk_scorer:
        return risk_scorer.calculate_risk_score(text_content, activity_data)
    else:
        return {
            'overall_score': 0.0,
            'risk_level': 'minimal',
            'toxic_score': 0.0,
            'anomaly_score': 0.0,
            'toxic_categories': [],
            'anomaly_features': {},
            'timestamp': datetime.now().isoformat()
        }
