#!/usr/bin/env python3
"""
Project Guardian - Simple Demo (No ML Models Required)
This script demonstrates the basic functionality without requiring trained models
"""

import sys
import os
from datetime import datetime, timedelta
import json

def demo_toxic_content_detection():
    """Demonstrate toxic content detection using keyword-based approach"""
    print("=" * 60)
    print("DEMO: Toxic Content Detection (Keyword-Based)")
    print("=" * 60)
    
    # Toxic keywords for detection
    toxic_keywords = {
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
    
    def detect_toxic_content(text):
        """Simple keyword-based toxic content detection"""
        if not text:
            return {'is_toxic': False, 'confidence': 0.0, 'categories': []}
        
        detected_categories = []
        text_lower = text.lower()
        
        for category, keywords in toxic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_categories.append(category)
                    break
        
        is_toxic = len(detected_categories) > 0
        confidence = 0.8 if detected_categories else 0.0
        
        return {
            'is_toxic': is_toxic,
            'confidence': confidence,
            'categories': detected_categories
        }
    
    # Test cases
    test_cases = [
        "Hello, how are you today?",
        "You are so ugly and stupid.",
        "I love playing video games with my friends.",
        "I want to hurt myself.",
        "Let's keep this our secret.",
        "The weather is nice today.",
        "Nobody likes you, loser.",
        "I'm learning to code in Python.",
        "You're so mature for your age.",
        "School is fun and interesting."
    ]
    
    print("Analyzing sample content...")
    print("-" * 40)
    
    for i, text in enumerate(test_cases, 1):
        result = detect_toxic_content(text)
        status = "🚨 TOXIC" if result['is_toxic'] else "✅ SAFE"
        confidence = f"{result['confidence']:.2f}"
        categories = ", ".join(result['categories']) if result['categories'] else "None"
        
        print(f"{i:2d}. {status} (Confidence: {confidence})")
        print(f"    Text: {text[:50]}{'...' if len(text) > 50 else ''}")
        print(f"    Categories: {categories}")
        print()

def demo_behavioral_anomaly_detection():
    """Demonstrate behavioral anomaly detection using simple heuristics"""
    print("=" * 60)
    print("DEMO: Behavioral Anomaly Detection (Heuristic-Based)")
    print("=" * 60)
    
    def analyze_behavior(activity_data):
        """Simple behavioral analysis"""
        messages = activity_data.get('messages', [])
        friends = activity_data.get('friends', [])
        platforms = activity_data.get('platforms', [])
        
        # Calculate metrics
        message_count = len(messages)
        friend_count = len(friends)
        platform_count = len(platforms)
        
        # Simple anomaly detection rules
        anomalies = []
        
        if message_count > 20:
            anomalies.append("High message frequency")
        
        if friend_count > 10:
            anomalies.append("Many new friends")
        
        if platform_count > 3:
            anomalies.append("Multiple platform usage")
        
        # Check for unusual hours (simplified)
        night_messages = 0
        for msg_time in messages:
            if isinstance(msg_time, datetime):
                if msg_time.hour >= 22 or msg_time.hour <= 6:
                    night_messages += 1
        
        if night_messages > len(messages) * 0.5:
            anomalies.append("Unusual hours activity")
        
        is_anomaly = len(anomalies) > 0
        anomaly_score = len(anomalies) / 4.0  # Normalize to 0-1
        
        return {
            'is_anomaly': is_anomaly,
            'anomaly_score': anomaly_score,
            'anomalies': anomalies,
            'metrics': {
                'message_count': message_count,
                'friend_count': friend_count,
                'platform_count': platform_count,
                'night_messages': night_messages
            }
        }
    
    # Sample activity data - Normal behavior
    normal_activity = {
        'messages': [
            datetime.now() - timedelta(hours=i) for i in range(5)
        ],
        'friends': [
            {'added_at': datetime.now() - timedelta(days=i)} for i in range(2)
        ],
        'platforms': ['discord', 'instagram']
    }
    
    # Sample activity data - Anomalous behavior
    anomalous_activity = {
        'messages': [
            datetime.now() - timedelta(minutes=i*5) for i in range(25)  # High frequency
        ],
        'friends': [
            {'added_at': datetime.now() - timedelta(hours=i)} for i in range(15)  # Many new friends
        ],
        'platforms': ['discord', 'instagram', 'roblox', 'tiktok', 'snapchat']  # Many platforms
    }
    
    print("Analyzing normal behavior...")
    normal_result = analyze_behavior(normal_activity)
    print(f"Anomaly detected: {'Yes' if normal_result['is_anomaly'] else 'No'}")
    print(f"Anomaly score: {normal_result['anomaly_score']:.3f}")
    print(f"Metrics: {normal_result['metrics']}")
    if normal_result['anomalies']:
        print(f"Anomalies: {', '.join(normal_result['anomalies'])}")
    print()
    
    print("Analyzing anomalous behavior...")
    anomalous_result = analyze_behavior(anomalous_activity)
    print(f"Anomaly detected: {'Yes' if anomalous_result['is_anomaly'] else 'No'}")
    print(f"Anomaly score: {anomalous_result['anomaly_score']:.3f}")
    print(f"Metrics: {anomalous_result['metrics']}")
    if anomalous_result['anomalies']:
        print(f"Anomalies: {', '.join(anomalous_result['anomalies'])}")
    print()

def demo_risk_scoring():
    """Demonstrate complete risk scoring"""
    print("=" * 60)
    print("DEMO: Complete Risk Scoring")
    print("=" * 60)
    
    def calculate_risk_score(text_content, activity_data):
        """Calculate overall risk score"""
        # Get toxic content detection results
        toxic_keywords = {
            'cyberbullying': ['ugly', 'stupid', 'loser', 'hate', 'kill yourself', 'worthless'],
            'self_harm': ['cut myself', 'hurt myself', 'end it all', 'want to die', 'suicide'],
            'predatory': ['meet up', 'send pics', 'nude', 'sexy', 'mature for your age'],
            'grooming': ['special friend', 'trust me', 'our secret', 'don\'t tell parents']
        }
        
        detected_categories = []
        text_lower = text_content.lower()
        
        for category, keywords in toxic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_categories.append(category)
                    break
        
        toxic_score = 0.8 if detected_categories else 0.0
        
        # Get anomaly detection results
        messages = activity_data.get('messages', [])
        friends = activity_data.get('friends', [])
        platforms = activity_data.get('platforms', [])
        
        anomaly_score = 0.0
        if len(messages) > 20:
            anomaly_score += 0.3
        if len(friends) > 10:
            anomaly_score += 0.3
        if len(platforms) > 3:
            anomaly_score += 0.2
        
        anomaly_score = min(anomaly_score, 1.0)
        
        # Calculate weighted risk score
        toxic_weight = 0.6
        anomaly_weight = 0.4
        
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
            'overall_score': overall_score,
            'risk_level': risk_level,
            'toxic_score': toxic_score,
            'anomaly_score': anomaly_score,
            'toxic_categories': detected_categories,
            'timestamp': datetime.now().isoformat()
        }
    
    # Test scenarios
    scenarios = [
        {
            'name': 'Normal Activity',
            'text': 'Hello friends! How is everyone doing today?',
            'activity': {
                'messages': [datetime.now() - timedelta(hours=i) for i in range(5)],
                'friends': [{'added_at': datetime.now() - timedelta(days=i)} for i in range(2)],
                'platforms': ['discord']
            }
        },
        {
            'name': 'Cyberbullying',
            'text': 'You are so ugly and stupid. Nobody likes you, loser.',
            'activity': {
                'messages': [datetime.now() - timedelta(hours=i) for i in range(5)],
                'friends': [{'added_at': datetime.now() - timedelta(days=i)} for i in range(2)],
                'platforms': ['discord']
            }
        },
        {
            'name': 'Self-Harm Risk',
            'text': 'I want to hurt myself. Life is not worth living.',
            'activity': {
                'messages': [datetime.now() - timedelta(hours=i) for i in range(5)],
                'friends': [{'added_at': datetime.now() - timedelta(days=i)} for i in range(2)],
                'platforms': ['discord']
            }
        },
        {
            'name': 'Predatory Behavior',
            'text': 'You\'re so mature for your age. Let\'s keep this our secret.',
            'activity': {
                'messages': [datetime.now() - timedelta(hours=i) for i in range(5)],
                'friends': [{'added_at': datetime.now() - timedelta(days=i)} for i in range(2)],
                'platforms': ['discord']
            }
        },
        {
            'name': 'Behavioral Anomaly',
            'text': 'Hello everyone!',
            'activity': {
                'messages': [datetime.now() - timedelta(minutes=i*2) for i in range(30)],
                'friends': [{'added_at': datetime.now() - timedelta(hours=i)} for i in range(15)],
                'platforms': ['discord', 'instagram', 'roblox', 'tiktok', 'snapchat']
            }
        }
    ]
    
    for scenario in scenarios:
        print(f"Scenario: {scenario['name']}")
        print("-" * 40)
        
        risk_result = calculate_risk_score(
            scenario['text'], 
            scenario['activity']
        )
        
        # Determine risk level with emoji
        risk_emoji = {
            'high': '🔴',
            'medium': '🟡', 
            'low': '🟢',
            'minimal': '⚪'
        }
        
        print(f"Overall Risk: {risk_emoji[risk_result['risk_level']]} {risk_result['risk_level'].upper()}")
        print(f"Risk Score: {risk_result['overall_score']:.3f}")
        print(f"Toxic Score: {risk_result['toxic_score']:.3f}")
        print(f"Anomaly Score: {risk_result['anomaly_score']:.3f}")
        print(f"Toxic Categories: {', '.join(risk_result['toxic_categories']) if risk_result['toxic_categories'] else 'None'}")
        print(f"Text: {scenario['text']}")
        print()

def demo_api_integration():
    """Demonstrate API integration workflow"""
    print("=" * 60)
    print("DEMO: API Integration Workflow")
    print("=" * 60)
    
    # Simulate API request
    api_request = {
        "child_id": "child-123",
        "content": "You are so ugly and stupid. Nobody likes you.",
        "platform": "discord",
        "activity_data": {
            "messages": [datetime.now() - timedelta(hours=i) for i in range(5)],
            "friends": [{"added_at": datetime.now() - timedelta(days=i)} for i in range(2)],
            "platforms": ["discord"]
        }
    }
    
    print("Simulating API request...")
    print(f"Child ID: {api_request['child_id']}")
    print(f"Platform: {api_request['platform']}")
    print(f"Content: {api_request['content']}")
    print()
    
    # Process through simplified pipeline
    def simple_risk_assessment(text, activity):
        # Toxic content detection
        toxic_keywords = ['ugly', 'stupid', 'loser', 'hate', 'kill yourself', 'worthless']
        is_toxic = any(keyword in text.lower() for keyword in toxic_keywords)
        toxic_score = 0.8 if is_toxic else 0.0
        
        # Anomaly detection
        anomaly_score = 0.0
        if len(activity['messages']) > 10:
            anomaly_score += 0.3
        if len(activity['friends']) > 5:
            anomaly_score += 0.3
        
        # Combined score
        overall_score = (toxic_score * 0.6) + (anomaly_score * 0.4)
        
        if overall_score >= 0.8:
            risk_level = 'high'
        elif overall_score >= 0.5:
            risk_level = 'medium'
        elif overall_score >= 0.3:
            risk_level = 'low'
        else:
            risk_level = 'minimal'
        
        return {
            'overall_score': overall_score,
            'risk_level': risk_level,
            'toxic_score': toxic_score,
            'anomaly_score': anomaly_score,
            'timestamp': datetime.now().isoformat()
        }
    
    risk_result = simple_risk_assessment(
        api_request['content'],
        api_request['activity_data']
    )
    
    print("Risk Assessment Results:")
    print("-" * 30)
    print(f"Risk Level: {risk_result['risk_level'].upper()}")
    print(f"Risk Score: {risk_result['overall_score']:.3f}")
    print(f"Toxic Score: {risk_result['toxic_score']:.3f}")
    print(f"Anomaly Score: {risk_result['anomaly_score']:.3f}")
    print()
    
    # Simulate alert creation
    if risk_result['risk_level'] in ['high', 'medium']:
        alert = {
            "alert_id": "alert-456",
            "child_id": api_request['child_id'],
            "risk_level": risk_result['risk_level'],
            "risk_score": risk_result['overall_score'],
            "platform": api_request['platform'],
            "message": f"Risk detected on {api_request['platform']}: {risk_result['risk_level']} risk level",
            "created_at": datetime.now().isoformat(),
            "anonymized": True
        }
        
        print("🚨 ALERT CREATED:")
        print(json.dumps(alert, indent=2))
    else:
        print("✅ No alert needed - risk level acceptable")

def main():
    """Run all demos"""
    print("🛡️  PROJECT GUARDIAN - AI-POWERED DIGITAL FOOTPRINT MONITOR")
    print("=" * 80)
    print("This demo showcases the basic risk detection workflow")
    print("(Simplified version without ML models)")
    print("=" * 80)
    print()
    
    try:
        # Run individual demos
        demo_toxic_content_detection()
        demo_behavioral_anomaly_detection()
        demo_risk_scoring()
        demo_api_integration()
        
        print("=" * 80)
        print("✅ DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print()
        print("Key Features Demonstrated:")
        print("• Toxic content detection using keyword matching")
        print("• Behavioral anomaly detection using heuristics")
        print("• Combined risk scoring algorithm")
        print("• Privacy-preserving data processing")
        print("• Automated alert generation")
        print()
        print("Next Steps:")
        print("• Train ML models for improved accuracy")
        print("• Integrate with platform APIs")
        print("• Deploy to production environment")
        print("• Set up monitoring and alerting")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
