#!/usr/bin/env python3
"""
Project Guardian - Demo Risk Detection Workflow
This script demonstrates the complete risk detection pipeline
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from app.ml_service import ToxicContentDetector, BehavioralAnomalyDetector, RiskScorer
from datetime import datetime, timedelta
import json

def demo_toxic_content_detection():
    """Demonstrate toxic content detection"""
    print("=" * 60)
    print("DEMO: Toxic Content Detection")
    print("=" * 60)
    
    # Initialize detector
    detector = ToxicContentDetector("ml_models/toxic_classifier")
    detector.load_model()
    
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
        result = detector.detect_toxic_content(text)
        status = "🚨 TOXIC" if result['is_toxic'] else "✅ SAFE"
        confidence = f"{result['confidence']:.2f}"
        categories = ", ".join(result['toxic_categories']) if result['toxic_categories'] else "None"
        
        print(f"{i:2d}. {status} (Confidence: {confidence})")
        print(f"    Text: {text[:50]}{'...' if len(text) > 50 else ''}")
        print(f"    Categories: {categories}")
        print()

def demo_behavioral_anomaly_detection():
    """Demonstrate behavioral anomaly detection"""
    print("=" * 60)
    print("DEMO: Behavioral Anomaly Detection")
    print("=" * 60)
    
    # Initialize detector
    detector = BehavioralAnomalyDetector("ml_models/anomaly_detector")
    detector.load_model()
    
    # Sample activity data - Normal behavior
    normal_activity = {
        'messages': [
            datetime.now() - timedelta(hours=i) for i in range(10)
        ],
        'friends': [
            {'added_at': datetime.now() - timedelta(days=i)} for i in range(3)
        ],
        'platforms': ['discord', 'instagram']
    }
    
    # Sample activity data - Anomalous behavior
    anomalous_activity = {
        'messages': [
            datetime.now() - timedelta(minutes=i*5) for i in range(50)  # High frequency
        ],
        'friends': [
            {'added_at': datetime.now() - timedelta(hours=i)} for i in range(20)  # Many new friends
        ],
        'platforms': ['discord', 'instagram', 'roblox', 'tiktok', 'snapchat']  # Many platforms
    }
    
    print("Analyzing normal behavior...")
    normal_result = detector.detect_anomaly(normal_activity)
    print(f"Anomaly detected: {'Yes' if normal_result['is_anomaly'] else 'No'}")
    print(f"Anomaly score: {normal_result['anomaly_score']:.3f}")
    print(f"Features: {normal_result['features']}")
    print()
    
    print("Analyzing anomalous behavior...")
    anomalous_result = detector.detect_anomaly(anomalous_activity)
    print(f"Anomaly detected: {'Yes' if anomalous_result['is_anomaly'] else 'No'}")
    print(f"Anomaly score: {anomalous_result['anomaly_score']:.3f}")
    print(f"Features: {anomalous_result['features']}")
    print()

def demo_risk_scoring():
    """Demonstrate complete risk scoring"""
    print("=" * 60)
    print("DEMO: Complete Risk Scoring")
    print("=" * 60)
    
    # Initialize components
    toxic_detector = ToxicContentDetector("ml_models/toxic_classifier")
    toxic_detector.load_model()
    
    anomaly_detector = BehavioralAnomalyDetector("ml_models/anomaly_detector")
    anomaly_detector.load_model()
    
    risk_scorer = RiskScorer(toxic_detector, anomaly_detector)
    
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
        
        risk_result = risk_scorer.calculate_risk_score(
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
    
    # Process through ML pipeline
    toxic_detector = ToxicContentDetector("ml_models/toxic_classifier")
    toxic_detector.load_model()
    
    anomaly_detector = BehavioralAnomalyDetector("ml_models/anomaly_detector")
    anomaly_detector.load_model()
    
    risk_scorer = RiskScorer(toxic_detector, anomaly_detector)
    
    risk_result = risk_scorer.calculate_risk_score(
        api_request['content'],
        api_request['activity_data']
    )
    
    print("Risk Assessment Results:")
    print("-" * 30)
    print(f"Risk Level: {risk_result['risk_level'].upper()}")
    print(f"Risk Score: {risk_result['overall_score']:.3f}")
    print(f"Toxic Categories: {', '.join(risk_result['toxic_categories'])}")
    print()
    
    # Simulate alert creation
    if risk_result['risk_level'] in ['high', 'medium']:
        alert = {
            "alert_id": "alert-456",
            "child_id": api_request['child_id'],
            "risk_level": risk_result['risk_level'],
            "risk_score": risk_result['overall_score'],
            "platform": api_request['platform'],
            "threat_categories": risk_result['toxic_categories'],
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
    print("This demo showcases the complete risk detection workflow")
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
        print("• Toxic content detection using NLP models")
        print("• Behavioral anomaly detection using ML")
        print("• Combined risk scoring algorithm")
        print("• Privacy-preserving data processing")
        print("• Automated alert generation")
        print()
        print("Next Steps:")
        print("• Train models with real datasets")
        print("• Integrate with platform APIs")
        print("• Deploy to production environment")
        print("• Set up monitoring and alerting")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        print("Make sure ML models are trained first:")
        print("  python ml_models/train_toxic_classifier.py")
        print("  python ml_models/train_anomaly_detector.py")

if __name__ == "__main__":
    main()
