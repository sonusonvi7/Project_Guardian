from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import get_collection
from app.ml_service import get_risk_score
from datetime import datetime, timedelta
import uuid

monitoring_bp = Blueprint('monitoring', __name__)

@monitoring_bp.route('/analyze', methods=['POST'])
@jwt_required()
def analyze_content():
    """Analyze content for potential risks"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['child_id', 'content', 'platform', 'activity_data']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        guardian_id = get_jwt_identity()
        
        # Verify child belongs to guardian
        child_profiles_collection = get_collection('child_profiles')
        child = child_profiles_collection.find_one({
            'child_id': data['child_id'],
            'guardian_id': guardian_id,
            'is_active': True
        })
        
        if not child:
            return jsonify({'error': 'Child profile not found'}), 404
        
        if not child.get('monitoring_enabled', True):
            return jsonify({'message': 'Monitoring disabled for this child'}), 200
        
        # Get risk score from ML models
        risk_result = get_risk_score(data['content'], data['activity_data'])
        
        # Log activity
        activity_logs_collection = get_collection('activity_logs')
        activity_log = {
            'log_id': str(uuid.uuid4()),
            'child_id': data['child_id'],
            'platform': data['platform'],
            'content_hash': hash(data['content']) % 1000000,  # Anonymized content hash
            'content_length': len(data['content']),
            'risk_score': risk_result['overall_score'],
            'risk_level': risk_result['risk_level'],
            'toxic_categories': risk_result['toxic_categories'],
            'timestamp': datetime.utcnow(),
            'anonymized': True
        }
        
        activity_logs_collection.insert_one(activity_log)
        
        # Create alert if risk threshold is exceeded
        alerts_collection = get_collection('alerts')
        risk_threshold = child.get('risk_threshold', 'medium')
        
        should_alert = False
        if risk_threshold == 'high' and risk_result['risk_level'] == 'high':
            should_alert = True
        elif risk_threshold == 'medium' and risk_result['risk_level'] in ['high', 'medium']:
            should_alert = True
        elif risk_threshold == 'low' and risk_result['risk_level'] in ['high', 'medium', 'low']:
            should_alert = True
        
        if should_alert:
            alert_data = {
                'alert_id': str(uuid.uuid4()),
                'child_id': data['child_id'],
                'guardian_id': guardian_id,
                'risk_level': risk_result['risk_level'],
                'risk_score': risk_result['overall_score'],
                'platform': data['platform'],
                'threat_categories': risk_result['toxic_categories'],
                'message': f"Risk detected on {data['platform']}: {risk_result['risk_level']} risk level",
                'created_at': datetime.utcnow(),
                'is_read': False,
                'anonymized': True
            }
            
            alerts_collection.insert_one(alert_data)
        
        return jsonify({
            'risk_assessment': risk_result,
            'alert_created': should_alert,
            'monitoring_active': True
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@monitoring_bp.route('/activity/<child_id>', methods=['GET'])
@jwt_required()
def get_activity_logs(child_id):
    """Get activity logs for a child"""
    try:
        guardian_id = get_jwt_identity()
        
        # Verify child belongs to guardian
        child_profiles_collection = get_collection('child_profiles')
        child = child_profiles_collection.find_one({
            'child_id': child_id,
            'guardian_id': guardian_id,
            'is_active': True
        })
        
        if not child:
            return jsonify({'error': 'Child profile not found'}), 404
        
        # Get query parameters
        limit = int(request.args.get('limit', 50))
        days = int(request.args.get('days', 7))
        
        # Calculate date range
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get activity logs
        activity_logs_collection = get_collection('activity_logs')
        logs = list(activity_logs_collection.find({
            'child_id': child_id,
            'timestamp': {'$gte': start_date}
        }).sort('timestamp', -1).limit(limit))
        
        # Calculate summary statistics
        total_logs = len(logs)
        high_risk_logs = len([log for log in logs if log['risk_level'] == 'high'])
        medium_risk_logs = len([log for log in logs if log['risk_level'] == 'medium'])
        
        # Platform breakdown
        platform_counts = {}
        for log in logs:
            platform = log['platform']
            platform_counts[platform] = platform_counts.get(platform, 0) + 1
        
        return jsonify({
            'logs': logs,
            'summary': {
                'total_logs': total_logs,
                'high_risk_logs': high_risk_logs,
                'medium_risk_logs': medium_risk_logs,
                'platform_breakdown': platform_counts,
                'date_range_days': days
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@monitoring_bp.route('/risk-trends/<child_id>', methods=['GET'])
@jwt_required()
def get_risk_trends(child_id):
    """Get risk trends for a child over time"""
    try:
        guardian_id = get_jwt_identity()
        
        # Verify child belongs to guardian
        child_profiles_collection = get_collection('child_profiles')
        child = child_profiles_collection.find_one({
            'child_id': child_id,
            'guardian_id': guardian_id,
            'is_active': True
        })
        
        if not child:
            return jsonify({'error': 'Child profile not found'}), 404
        
        # Get query parameters
        days = int(request.args.get('days', 30))
        
        # Calculate date range
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get activity logs grouped by day
        activity_logs_collection = get_collection('activity_logs')
        
        # Aggregate risk scores by day
        pipeline = [
            {
                '$match': {
                    'child_id': child_id,
                    'timestamp': {'$gte': start_date}
                }
            },
            {
                '$group': {
                    '_id': {
                        'year': {'$year': '$timestamp'},
                        'month': {'$month': '$timestamp'},
                        'day': {'$dayOfMonth': '$timestamp'}
                    },
                    'avg_risk_score': {'$avg': '$risk_score'},
                    'max_risk_score': {'$max': '$risk_score'},
                    'count': {'$sum': 1},
                    'high_risk_count': {
                        '$sum': {
                            '$cond': [{'$eq': ['$risk_level', 'high']}, 1, 0]
                        }
                    }
                }
            },
            {
                '$sort': {'_id.year': 1, '_id.month': 1, '_id.day': 1}
            }
        ]
        
        trends = list(activity_logs_collection.aggregate(pipeline))
        
        # Format trends data
        formatted_trends = []
        for trend in trends:
            formatted_trends.append({
                'date': f"{trend['_id']['year']}-{trend['_id']['month']:02d}-{trend['_id']['day']:02d}",
                'avg_risk_score': round(trend['avg_risk_score'], 3),
                'max_risk_score': round(trend['max_risk_score'], 3),
                'total_activities': trend['count'],
                'high_risk_activities': trend['high_risk_count']
            })
        
        return jsonify({
            'trends': formatted_trends,
            'period_days': days,
            'child_name': child['name']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
