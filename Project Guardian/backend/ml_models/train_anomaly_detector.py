#!/usr/bin/env python3
"""
Train behavioral anomaly detection model
This model learns normal behavioral patterns and detects deviations
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report
import pickle
import os
from datetime import datetime, timedelta
import random

class BehavioralAnomalyTrainer:
    """Train behavioral anomaly detection model"""
    
    def __init__(self, contamination=0.1):
        self.contamination = contamination
        self.model = IsolationForest(contamination=contamination, random_state=42)
        self.scaler = StandardScaler()
        self.feature_names = [
            'messages_per_hour', 'new_friends_count', 'unusual_hours_activity',
            'platform_switching_frequency', 'content_length_variance',
            'response_time_variance', 'emoji_usage_change', 'language_complexity'
        ]
    
    def generate_sample_data(self, n_samples=1000):
        """Generate sample behavioral data"""
        np.random.seed(42)
        data = []
        
        # Generate normal behavior patterns
        for i in range(int(n_samples * 0.8)):
            sample = {
                'messages_per_hour': np.random.normal(5, 2),  # Normal: 3-7 messages/hour
                'new_friends_count': np.random.poisson(2),    # Normal: 0-4 new friends/day
                'unusual_hours_activity': np.random.beta(2, 8),  # Normal: low night activity
                'platform_switching_frequency': np.random.beta(3, 7),  # Normal: moderate switching
                'content_length_variance': np.random.gamma(2, 50),  # Normal: moderate variance
                'response_time_variance': np.random.gamma(1.5, 30),  # Normal: moderate response time
                'emoji_usage_change': np.random.beta(4, 6),  # Normal: moderate emoji usage
                'language_complexity': np.random.normal(8, 2)  # Normal: 6-10 words per message
            }
            data.append(sample)
        
        # Generate anomalous behavior patterns
        for i in range(int(n_samples * 0.2)):
            sample = {
                'messages_per_hour': np.random.normal(15, 5),  # Anomaly: high message rate
                'new_friends_count': np.random.poisson(8),    # Anomaly: many new friends
                'unusual_hours_activity': np.random.beta(6, 4),  # Anomaly: high night activity
                'platform_switching_frequency': np.random.beta(8, 2),  # Anomaly: frequent switching
                'content_length_variance': np.random.gamma(5, 100),  # Anomaly: high variance
                'response_time_variance': np.random.gamma(3, 60),  # Anomaly: high response variance
                'emoji_usage_change': np.random.beta(8, 2),  # Anomaly: high emoji usage
                'language_complexity': np.random.normal(15, 5)  # Anomaly: complex language
            }
            data.append(sample)
        
        # Shuffle data
        random.shuffle(data)
        
        return data
    
    def prepare_features(self, data):
        """Prepare features for training"""
        df = pd.DataFrame(data)
        
        # Extract feature matrix
        X = df[self.feature_names].values
        
        # Handle any NaN values
        X = np.nan_to_num(X, nan=0.0)
        
        return X
    
    def train(self, data):
        """Train the anomaly detection model"""
        # Prepare features
        X = self.prepare_features(data)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        
        # Evaluate model
        predictions = self.model.predict(X_scaled)
        anomaly_scores = self.model.decision_function(X_scaled)
        
        # Count anomalies
        n_anomalies = sum(predictions == -1)
        n_normal = sum(predictions == 1)
        
        print(f"Detected {n_anomalies} anomalies out of {len(data)} samples")
        print(f"Anomaly rate: {n_anomalies/len(data):.2%}")
        
        return predictions, anomaly_scores
    
    def save_model(self, model_path):
        """Save the trained model and scaler"""
        os.makedirs(model_path, exist_ok=True)
        
        # Save model and scaler
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'contamination': self.contamination
        }
        
        model_file = os.path.join(model_path, 'anomaly_model.pkl')
        with open(model_file, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Anomaly detection model saved to {model_file}")

def main():
    """Main training function"""
    print("Training Behavioral Anomaly Detection Model")
    print("=" * 50)
    
    # Initialize trainer
    trainer = BehavioralAnomalyTrainer(contamination=0.1)
    
    # Generate sample data
    print("Generating sample behavioral data...")
    data = trainer.generate_sample_data(n_samples=1000)
    print(f"Generated {len(data)} behavioral samples")
    
    # Train model
    print("\nTraining anomaly detection model...")
    predictions, scores = trainer.train(data)
    
    # Save model
    model_path = "anomaly_detector"
    trainer.save_model(model_path)
    
    print("\nTraining completed successfully!")
    print(f"Model saved to: {model_path}")

if __name__ == "__main__":
    main()
