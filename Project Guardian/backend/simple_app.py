#!/usr/bin/env python3
"""
Project Guardian - Simple Flask App (No ML Models Required)
This version runs without requiring trained ML models
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import uuid
import os

# Create Flask application
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
app.config['JWT_SECRET_KEY'] = 'jwt-secret-key-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
CORS(app)
JWTManager(app)

# In-memory storage for demo (replace with MongoDB in production)
users_db = {}
children_db = {}
alerts_db = {}

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new guardian"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if user already exists
        if data['email'] in users_db:
            return jsonify({'error': 'User already exists'}), 409
        
        # Create new user
        user_id = str(uuid.uuid4())
        user_data = {
            'user_id': user_id,
            'email': data['email'],
            'password_hash': generate_password_hash(data['password']),
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'phone': data.get('phone', ''),
            'created_at': datetime.utcnow().isoformat(),
            'is_active': True,
            'role': 'guardian'
        }
        
        users_db[data['email']] = user_data
        
        # Create access token
        access_token = create_access_token(identity=user_id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': {
                'user_id': user_data['user_id'],
                'email': user_data['email'],
                'first_name': user_data['first_name'],
                'last_name': user_data['last_name']
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login guardian"""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password required'}), 400
        
        user = users_db.get(data['email'])
        
        if not user or not check_password_hash(user['password_hash'], data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.get('is_active', True):
            return jsonify({'error': 'Account is deactivated'}), 401
        
        # Create access token
        access_token = create_access_token(identity=user['user_id'])
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'user_id': user['user_id'],
                'email': user['email'],
                'first_name': user['first_name'],
                'last_name': user['last_name']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get guardian profile"""
    try:
        user_id = get_jwt_identity()
        
        # Find user by ID
        user = None
        for email, user_data in users_db.items():
            if user_data['user_id'] == user_id:
                user = user_data
                break
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user_id': user['user_id'],
            'email': user['email'],
            'first_name': user['first_name'],
            'last_name': user['last_name'],
            'phone': user.get('phone', ''),
            'created_at': user['created_at']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/guardian/children', methods=['GET'])
@jwt_required()
def get_children():
    """Get all children for the guardian"""
    try:
        guardian_id = get_jwt_identity()
        
        # Filter children by guardian
        children = [child for child in children_db.values() if child['guardian_id'] == guardian_id]
        
        return jsonify({
            'children': children,
            'count': len(children)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/guardian/children', methods=['POST'])
@jwt_required()
def add_child():
    """Add a new child profile"""
    try:
        guardian_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'age', 'platform_accounts']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Create child profile
        child_id = str(uuid.uuid4())
        child_data = {
            'child_id': child_id,
            'guardian_id': guardian_id,
            'name': data['name'],
            'age': data['age'],
            'platform_accounts': data['platform_accounts'],
            'monitoring_enabled': data.get('monitoring_enabled', True),
            'risk_threshold': data.get('risk_threshold', 'medium'),
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'is_active': True,
            'current_risk_score': 0.0,
            'last_activity': None
        }
        
        children_db[child_id] = child_data
        
        return jsonify({
            'message': 'Child profile created successfully',
            'child_id': child_data['child_id']
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/guardian/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get guardian dashboard data"""
    try:
        guardian_id = get_jwt_identity()
        
        # Get children
        children = [child for child in children_db.values() if child['guardian_id'] == guardian_id and child['is_active']]
        
        # Get recent alerts
        child_ids = [child['child_id'] for child in children]
        recent_alerts = [alert for alert in alerts_db.values() if alert['child_id'] in child_ids]
        recent_alerts.sort(key=lambda x: x['created_at'], reverse=True)
        recent_alerts = recent_alerts[:10]
        
        # Calculate summary statistics
        total_alerts = len([alert for alert in alerts_db.values() if alert['child_id'] in child_ids])
        high_risk_alerts = len([alert for alert in alerts_db.values() if alert['child_id'] in child_ids and alert['risk_level'] == 'high'])
        
        return jsonify({
            'children': children,
            'recent_alerts': recent_alerts,
            'summary': {
                'total_children': len(children),
                'total_alerts': total_alerts,
                'high_risk_alerts': high_risk_alerts,
                'active_monitoring': len([c for c in children if c.get('monitoring_enabled', True)])
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/monitoring/analyze', methods=['POST'])
@jwt_required()
def analyze_content():
    """Analyze content for potential risks (simplified version)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['child_id', 'content', 'platform', 'activity_data']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        guardian_id = get_jwt_identity()
        
        # Verify child belongs to guardian
        child = children_db.get(data['child_id'])
        if not child or child['guardian_id'] != guardian_id:
            return jsonify({'error': 'Child profile not found'}), 404
        
        if not child.get('monitoring_enabled', True):
            return jsonify({'message': 'Monitoring disabled for this child'}), 200
        
        # Simple risk assessment
        content = data['content'].lower()
        
        # Toxic keywords
        toxic_keywords = {
            'cyberbullying': ['ugly', 'stupid', 'loser', 'hate', 'kill yourself', 'worthless'],
            'self_harm': ['cut myself', 'hurt myself', 'end it all', 'want to die', 'suicide'],
            'predatory': ['meet up', 'send pics', 'nude', 'sexy', 'mature for your age'],
            'grooming': ['special friend', 'trust me', 'our secret', 'don\'t tell parents']
        }
        
        detected_categories = []
        for category, keywords in toxic_keywords.items():
            for keyword in keywords:
                if keyword in content:
                    detected_categories.append(category)
                    break
        
        toxic_score = 0.8 if detected_categories else 0.0
        
        # Anomaly detection
        activity = data['activity_data']
        anomaly_score = 0.0
        if len(activity.get('messages', [])) > 20:
            anomaly_score += 0.3
        if len(activity.get('friends', [])) > 10:
            anomaly_score += 0.3
        if len(activity.get('platforms', [])) > 3:
            anomaly_score += 0.2
        
        anomaly_score = min(anomaly_score, 1.0)
        
        # Combined risk score
        overall_score = (toxic_score * 0.6) + (anomaly_score * 0.4)
        
        if overall_score >= 0.8:
            risk_level = 'high'
        elif overall_score >= 0.5:
            risk_level = 'medium'
        elif overall_score >= 0.3:
            risk_level = 'low'
        else:
            risk_level = 'minimal'
        
        risk_result = {
            'overall_score': overall_score,
            'risk_level': risk_level,
            'toxic_score': toxic_score,
            'anomaly_score': anomaly_score,
            'toxic_categories': detected_categories,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Create alert if risk threshold is exceeded
        should_alert = False
        risk_threshold = child.get('risk_threshold', 'medium')
        
        if risk_threshold == 'high' and risk_level == 'high':
            should_alert = True
        elif risk_threshold == 'medium' and risk_level in ['high', 'medium']:
            should_alert = True
        elif risk_threshold == 'low' and risk_level in ['high', 'medium', 'low']:
            should_alert = True
        
        if should_alert:
            alert_id = str(uuid.uuid4())
            alert_data = {
                'alert_id': alert_id,
                'child_id': data['child_id'],
                'guardian_id': guardian_id,
                'risk_level': risk_level,
                'risk_score': overall_score,
                'platform': data['platform'],
                'threat_categories': detected_categories,
                'message': f"Risk detected on {data['platform']}: {risk_level} risk level",
                'created_at': datetime.utcnow().isoformat(),
                'is_read': False,
                'anonymized': True
            }
            
            alerts_db[alert_id] = alert_data
        
        return jsonify({
            'risk_assessment': risk_result,
            'alert_created': should_alert,
            'monitoring_active': True
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts/', methods=['GET'])
@jwt_required()
def get_alerts():
    """Get all alerts for the guardian"""
    try:
        guardian_id = get_jwt_identity()
        
        # Get query parameters
        limit = int(request.args.get('limit', 50))
        risk_level = request.args.get('risk_level')
        child_id = request.args.get('child_id')
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        
        # Filter alerts
        alerts = [alert for alert in alerts_db.values() if alert['guardian_id'] == guardian_id]
        
        if risk_level:
            alerts = [alert for alert in alerts if alert['risk_level'] == risk_level]
        
        if child_id:
            alerts = [alert for alert in alerts if alert['child_id'] == child_id]
        
        if unread_only:
            alerts = [alert for alert in alerts if not alert['is_read']]
        
        # Sort by creation date and limit
        alerts.sort(key=lambda x: x['created_at'], reverse=True)
        alerts = alerts[:limit]
        
        # Add child names
        for alert in alerts:
            child = children_db.get(alert['child_id'])
            alert['child_name'] = child['name'] if child else 'Unknown'
        
        return jsonify({
            'alerts': alerts,
            'count': len(alerts)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    }), 200

if __name__ == '__main__':
    print("🛡️  Starting Project Guardian Simple API Server")
    print("=" * 50)
    print("Server will be available at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api")
    print("Health check: http://localhost:5000/api/health")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
