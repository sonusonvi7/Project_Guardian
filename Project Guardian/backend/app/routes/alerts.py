from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import get_collection
from datetime import datetime, timedelta

alerts_bp = Blueprint('alerts', __name__)

@alerts_bp.route('/', methods=['GET'])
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
        
        # Build query
        query = {'guardian_id': guardian_id}
        
        if risk_level:
            query['risk_level'] = risk_level
        
        if child_id:
            query['child_id'] = child_id
        
        if unread_only:
            query['is_read'] = False
        
        # Get alerts
        alerts_collection = get_collection('alerts')
        alerts = list(alerts_collection.find(query).sort('created_at', -1).limit(limit))
        
        # Get child names for display
        child_profiles_collection = get_collection('child_profiles')
        child_ids = list(set([alert['child_id'] for alert in alerts]))
        children = {child['child_id']: child['name'] for child in 
                   child_profiles_collection.find({'child_id': {'$in': child_ids}})}
        
        # Add child names to alerts
        for alert in alerts:
            alert['child_name'] = children.get(alert['child_id'], 'Unknown')
        
        return jsonify({
            'alerts': alerts,
            'count': len(alerts)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/<alert_id>', methods=['GET'])
@jwt_required()
def get_alert(alert_id):
    """Get specific alert details"""
    try:
        guardian_id = get_jwt_identity()
        alerts_collection = get_collection('alerts')
        
        alert = alerts_collection.find_one({
            'alert_id': alert_id,
            'guardian_id': guardian_id
        })
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        # Get child name
        child_profiles_collection = get_collection('child_profiles')
        child = child_profiles_collection.find_one({'child_id': alert['child_id']})
        alert['child_name'] = child['name'] if child else 'Unknown'
        
        return jsonify(alert), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/<alert_id>/read', methods=['PUT'])
@jwt_required()
def mark_alert_read(alert_id):
    """Mark alert as read"""
    try:
        guardian_id = get_jwt_identity()
        alerts_collection = get_collection('alerts')
        
        result = alerts_collection.update_one(
            {'alert_id': alert_id, 'guardian_id': guardian_id},
            {'$set': {'is_read': True, 'read_at': datetime.utcnow()}}
        )
        
        if result.modified_count > 0:
            return jsonify({'message': 'Alert marked as read'}), 200
        else:
            return jsonify({'error': 'Alert not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/mark-all-read', methods=['PUT'])
@jwt_required()
def mark_all_alerts_read():
    """Mark all alerts as read"""
    try:
        guardian_id = get_jwt_identity()
        alerts_collection = get_collection('alerts')
        
        result = alerts_collection.update_many(
            {'guardian_id': guardian_id, 'is_read': False},
            {'$set': {'is_read': True, 'read_at': datetime.utcnow()}}
        )
        
        return jsonify({
            'message': f'{result.modified_count} alerts marked as read'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_alert_stats():
    """Get alert statistics for the guardian"""
    try:
        guardian_id = get_jwt_identity()
        alerts_collection = get_collection('alerts')
        
        # Get child IDs for this guardian
        child_profiles_collection = get_collection('child_profiles')
        child_ids = [child['child_id'] for child in 
                    child_profiles_collection.find({'guardian_id': guardian_id, 'is_active': True})]
        
        # Calculate statistics
        total_alerts = alerts_collection.count_documents({'guardian_id': guardian_id})
        unread_alerts = alerts_collection.count_documents({
            'guardian_id': guardian_id,
            'is_read': False
        })
        
        # Risk level breakdown
        risk_levels = ['high', 'medium', 'low', 'minimal']
        risk_breakdown = {}
        for level in risk_levels:
            count = alerts_collection.count_documents({
                'guardian_id': guardian_id,
                'risk_level': level
            })
            risk_breakdown[level] = count
        
        # Recent alerts (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_alerts = alerts_collection.count_documents({
            'guardian_id': guardian_id,
            'created_at': {'$gte': week_ago}
        })
        
        # Platform breakdown
        platform_pipeline = [
            {'$match': {'guardian_id': guardian_id}},
            {'$group': {'_id': '$platform', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        platform_breakdown = list(alerts_collection.aggregate(platform_pipeline))
        
        # Threat category breakdown
        threat_pipeline = [
            {'$match': {'guardian_id': guardian_id}},
            {'$unwind': '$threat_categories'},
            {'$group': {'_id': '$threat_categories', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        threat_breakdown = list(alerts_collection.aggregate(threat_pipeline))
        
        return jsonify({
            'total_alerts': total_alerts,
            'unread_alerts': unread_alerts,
            'recent_alerts_7_days': recent_alerts,
            'risk_breakdown': risk_breakdown,
            'platform_breakdown': platform_breakdown,
            'threat_breakdown': threat_breakdown
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/educational-resources', methods=['GET'])
@jwt_required()
def get_educational_resources():
    """Get educational resources based on alert patterns"""
    try:
        guardian_id = get_jwt_identity()
        alerts_collection = get_collection('alerts')
        
        # Get recent threat categories
        recent_alerts = list(alerts_collection.find({
            'guardian_id': guardian_id,
            'created_at': {'$gte': datetime.utcnow() - timedelta(days=30)}
        }))
        
        # Extract threat categories
        threat_categories = set()
        for alert in recent_alerts:
            threat_categories.update(alert.get('threat_categories', []))
        
        # Educational resources based on threat categories
        resources = {
            'cyberbullying': {
                'title': 'Understanding Cyberbullying',
                'description': 'Learn how to recognize and address cyberbullying incidents',
                'resources': [
                    'https://www.stopbullying.gov/cyberbullying/what-is-it',
                    'https://www.commonsensemedia.org/articles/how-to-help-kids-deal-with-cyberbullying'
                ],
                'tips': [
                    'Encourage open communication with your child',
                    'Teach them to block and report bullies',
                    'Document incidents for school authorities',
                    'Consider professional counseling if needed'
                ]
            },
            'self_harm': {
                'title': 'Self-Harm Warning Signs',
                'description': 'Recognizing signs of self-harm and getting help',
                'resources': [
                    'https://www.nimh.nih.gov/health/topics/suicide-prevention',
                    'https://www.crisistextline.org/'
                ],
                'tips': [
                    'Take all self-harm threats seriously',
                    'Seek immediate professional help',
                    'Remove access to harmful objects',
                    'Maintain constant supervision'
                ]
            },
            'predatory': {
                'title': 'Online Predator Awareness',
                'description': 'Protecting children from online predators',
                'resources': [
                    'https://www.fbi.gov/scams-and-safety/common-scams-and-crimes/child-exploitation',
                    'https://www.missingkids.org/gethelpnow/cybertipline'
                ],
                'tips': [
                    'Monitor online friendships and communications',
                    'Teach children about stranger danger online',
                    'Report suspicious behavior to authorities',
                    'Use parental controls and monitoring software'
                ]
            },
            'grooming': {
                'title': 'Grooming Prevention',
                'description': 'Understanding and preventing grooming behavior',
                'resources': [
                    'https://www.nspcc.org.uk/what-is-child-abuse/types-of-abuse/grooming/',
                    'https://www.childnet.com/resources/online-grooming'
                ],
                'tips': [
                    'Educate children about grooming tactics',
                    'Monitor unusual gifts or attention from adults',
                    'Encourage children to report uncomfortable situations',
                    'Maintain open communication about online activities'
                ]
            }
        }
        
        # Filter resources based on detected threats
        relevant_resources = {}
        if threat_categories:
            for category in threat_categories:
                if category in resources:
                    relevant_resources[category] = resources[category]
        else:
            # Provide general resources if no specific threats detected
            relevant_resources['general'] = {
                'title': 'General Online Safety',
                'description': 'General tips for keeping children safe online',
                'resources': [
                    'https://www.commonsensemedia.org/articles/online-safety',
                    'https://www.fbi.gov/scams-and-safety/common-scams-and-crimes/child-exploitation'
                ],
                'tips': [
                    'Set clear rules about online behavior',
                    'Use parental controls and monitoring',
                    'Encourage open communication',
                    'Stay informed about new apps and platforms'
                ]
            }
        
        return jsonify({
            'detected_threats': list(threat_categories),
            'resources': relevant_resources,
            'last_updated': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
