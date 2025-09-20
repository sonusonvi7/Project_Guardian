from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import get_collection
from datetime import datetime
import uuid

guardian_bp = Blueprint('guardian', __name__)

@guardian_bp.route('/children', methods=['GET'])
@jwt_required()
def get_children():
    """Get all children for the guardian"""
    try:
        guardian_id = get_jwt_identity()
        child_profiles_collection = get_collection('child_profiles')
        
        children = list(child_profiles_collection.find(
            {'guardian_id': guardian_id},
            {'_id': 0, 'password_hash': 0}  # Exclude sensitive data
        ))
        
        return jsonify({
            'children': children,
            'count': len(children)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@guardian_bp.route('/children', methods=['POST'])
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
        
        child_profiles_collection = get_collection('child_profiles')
        
        # Create child profile
        child_data = {
            'child_id': str(uuid.uuid4()),
            'guardian_id': guardian_id,
            'name': data['name'],
            'age': data['age'],
            'platform_accounts': data['platform_accounts'],
            'monitoring_enabled': data.get('monitoring_enabled', True),
            'risk_threshold': data.get('risk_threshold', 'medium'),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'is_active': True
        }
        
        result = child_profiles_collection.insert_one(child_data)
        
        if result.inserted_id:
            return jsonify({
                'message': 'Child profile created successfully',
                'child_id': child_data['child_id']
            }), 201
        else:
            return jsonify({'error': 'Failed to create child profile'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@guardian_bp.route('/children/<child_id>', methods=['GET'])
@jwt_required()
def get_child(child_id):
    """Get specific child profile"""
    try:
        guardian_id = get_jwt_identity()
        child_profiles_collection = get_collection('child_profiles')
        
        child = child_profiles_collection.find_one({
            'child_id': child_id,
            'guardian_id': guardian_id
        }, {'_id': 0, 'password_hash': 0})
        
        if not child:
            return jsonify({'error': 'Child profile not found'}), 404
        
        return jsonify(child), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@guardian_bp.route('/children/<child_id>', methods=['PUT'])
@jwt_required()
def update_child(child_id):
    """Update child profile"""
    try:
        guardian_id = get_jwt_identity()
        data = request.get_json()
        
        child_profiles_collection = get_collection('child_profiles')
        
        # Check if child belongs to guardian
        child = child_profiles_collection.find_one({
            'child_id': child_id,
            'guardian_id': guardian_id
        })
        
        if not child:
            return jsonify({'error': 'Child profile not found'}), 404
        
        # Prepare update data
        update_data = {}
        allowed_fields = ['name', 'age', 'platform_accounts', 'monitoring_enabled', 'risk_threshold']
        
        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]
        
        if not update_data:
            return jsonify({'error': 'No valid fields to update'}), 400
        
        update_data['updated_at'] = datetime.utcnow()
        
        result = child_profiles_collection.update_one(
            {'child_id': child_id, 'guardian_id': guardian_id},
            {'$set': update_data}
        )
        
        if result.modified_count > 0:
            return jsonify({'message': 'Child profile updated successfully'}), 200
        else:
            return jsonify({'error': 'No changes made'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@guardian_bp.route('/children/<child_id>', methods=['DELETE'])
@jwt_required()
def delete_child(child_id):
    """Delete child profile"""
    try:
        guardian_id = get_jwt_identity()
        child_profiles_collection = get_collection('child_profiles')
        
        # Soft delete - mark as inactive
        result = child_profiles_collection.update_one(
            {'child_id': child_id, 'guardian_id': guardian_id},
            {'$set': {'is_active': False, 'deleted_at': datetime.utcnow()}}
        )
        
        if result.modified_count > 0:
            return jsonify({'message': 'Child profile deleted successfully'}), 200
        else:
            return jsonify({'error': 'Child profile not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@guardian_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get guardian dashboard data"""
    try:
        guardian_id = get_jwt_identity()
        
        # Get children
        child_profiles_collection = get_collection('child_profiles')
        children = list(child_profiles_collection.find({
            'guardian_id': guardian_id,
            'is_active': True
        }, {'_id': 0, 'password_hash': 0}))
        
        # Get recent alerts
        alerts_collection = get_collection('alerts')
        child_ids = [child['child_id'] for child in children]
        
        recent_alerts = list(alerts_collection.find({
            'child_id': {'$in': child_ids}
        }).sort('created_at', -1).limit(10))
        
        # Calculate summary statistics
        total_alerts = alerts_collection.count_documents({
            'child_id': {'$in': child_ids}
        })
        
        high_risk_alerts = alerts_collection.count_documents({
            'child_id': {'$in': child_ids},
            'risk_level': 'high'
        })
        
        # Get activity summary for each child
        activity_logs_collection = get_collection('activity_logs')
        for child in children:
            child_activity = list(activity_logs_collection.find({
                'child_id': child['child_id']
            }).sort('timestamp', -1).limit(1))
            
            if child_activity:
                child['last_activity'] = child_activity[0]['timestamp']
                child['current_risk_score'] = child_activity[0].get('risk_score', 0.0)
            else:
                child['last_activity'] = None
                child['current_risk_score'] = 0.0
        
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
