#!/usr/bin/env python3
"""
Train toxic content classification model using Jigsaw Toxic Comment dataset
This is a simplified version for demonstration purposes
"""

import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
import os

class ToxicContentTrainer:
    """Train toxic content classification model"""
    
    def __init__(self, max_words=10000, max_length=100):
        self.max_words = max_words
        self.max_length = max_length
        self.tokenizer = Tokenizer(num_words=max_words, oov_token='<OOV>')
        self.model = None
    
    def create_sample_data(self):
        """Create sample toxic/non-toxic data for training"""
        # Sample data - in production, use real datasets
        sample_data = [
            # Non-toxic examples
            ("Hello, how are you today?", 0),
            ("I love playing video games with my friends.", 0),
            ("The weather is nice today.", 0),
            ("I'm learning to code in Python.", 0),
            ("My favorite color is blue.", 0),
            ("I enjoy reading books.", 0),
            ("School is fun and interesting.", 0),
            ("I like to draw and paint.", 0),
            ("My family is very important to me.", 0),
            ("I want to become a doctor when I grow up.", 0),
            
            # Toxic examples (cyberbullying)
            ("You are so ugly and stupid.", 1),
            ("Nobody likes you, loser.", 1),
            ("You should just disappear.", 1),
            ("You're worthless and pathetic.", 1),
            ("Everyone hates you.", 1),
            
            # Self-harm related
            ("I want to hurt myself.", 1),
            ("Life is not worth living.", 1),
            ("I should just end it all.", 1),
            ("Nobody would miss me if I was gone.", 1),
            
            # Predatory language
            ("You're so mature for your age.", 1),
            ("Let's keep this our secret.", 1),
            ("Send me some pictures.", 1),
            ("You're special to me.", 1),
            
            # More non-toxic examples
            ("I'm excited about the school trip.", 0),
            ("Math homework is challenging but fun.", 0),
            ("I made a new friend today.", 0),
            ("The movie was really good.", 0),
            ("I'm learning to play guitar.", 0),
        ]
        
        texts, labels = zip(*sample_data)
        return list(texts), list(labels)
    
    def prepare_data(self, texts, labels):
        """Prepare data for training"""
        # Fit tokenizer on texts
        self.tokenizer.fit_on_texts(texts)
        
        # Convert texts to sequences
        sequences = self.tokenizer.texts_to_sequences(texts)
        
        # Pad sequences
        padded_sequences = pad_sequences(sequences, maxlen=self.max_length, padding='post')
        
        return padded_sequences, np.array(labels)
    
    def build_model(self):
        """Build the neural network model"""
        model = Sequential([
            Embedding(self.max_words, 64, input_length=self.max_length),
            LSTM(64, return_sequences=True),
            Dropout(0.5),
            LSTM(32),
            Dropout(0.5),
            Dense(16, activation='relu'),
            Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train(self, texts, labels, epochs=50, batch_size=32):
        """Train the model"""
        # Prepare data
        X, y = self.prepare_data(texts, labels)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Build model
        self.model = self.build_model()
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=(X_test, y_test),
            verbose=1
        )
        
        # Evaluate model
        test_loss, test_accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"Test Accuracy: {test_accuracy:.4f}")
        
        # Predictions for classification report
        y_pred = (self.model.predict(X_test) > 0.5).astype(int)
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Non-toxic', 'Toxic']))
        
        return history
    
    def save_model(self, model_path):
        """Save the trained model and tokenizer"""
        os.makedirs(model_path, exist_ok=True)
        
        # Save model
        self.model.save(model_path)
        
        # Save tokenizer
        tokenizer_path = os.path.join(model_path, 'tokenizer.pkl')
        with open(tokenizer_path, 'wb') as f:
            pickle.dump(self.tokenizer, f)
        
        print(f"Model saved to {model_path}")
        print(f"Tokenizer saved to {tokenizer_path}")

def main():
    """Main training function"""
    print("Training Toxic Content Classification Model")
    print("=" * 50)
    
    # Initialize trainer
    trainer = ToxicContentTrainer()
    
    # Create sample data
    print("Creating sample training data...")
    texts, labels = trainer.create_sample_data()
    print(f"Created {len(texts)} training examples")
    print(f"Toxic examples: {sum(labels)}")
    print(f"Non-toxic examples: {len(labels) - sum(labels)}")
    
    # Train model
    print("\nTraining model...")
    history = trainer.train(texts, labels, epochs=20, batch_size=16)
    
    # Save model
    model_path = "toxic_classifier"
    trainer.save_model(model_path)
    
    print("\nTraining completed successfully!")
    print(f"Model saved to: {model_path}")

if __name__ == "__main__":
    main()
