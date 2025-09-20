from pymongo import MongoClient
from datetime import datetime
import os

client = None
db = None

def init_db(app):
    """Initialize database connection"""
    global client, db
    client = MongoClient(app.config['MONGODB_URI'])
    db = client.get_default_database()
    
    # Create indexes for better performance
    create_indexes()

def create_indexes():
    """Create database indexes"""
    # User indexes
    db.users.create_index("email", unique=True)
    db.users.create_index("created_at")
    
    # Child profile indexes
    db.child_profiles.create_index("guardian_id")
    db.child_profiles.create_index("platform_accounts.platform")
    
    # Alert indexes
    db.alerts.create_index("child_id")
    db.alerts.create_index("created_at")
    db.alerts.create_index("risk_level")
    db.alerts.create_index([("child_id", 1), ("created_at", -1)])
    
    # Activity logs indexes
    db.activity_logs.create_index("child_id")
    db.activity_logs.create_index("timestamp")
    db.activity_logs.create_index([("child_id", 1), ("timestamp", -1)])

def get_db():
    """Get database instance"""
    return db

def get_collection(collection_name):
    """Get collection instance"""
    return db[collection_name]
