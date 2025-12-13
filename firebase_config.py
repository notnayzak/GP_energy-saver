import firebase_admin
from firebase_admin import credentials, firestore
from django.conf import settings
import os

def initialize_firebase():
    """Initialize Firebase Admin SDK"""
    if not firebase_admin._apps:
        try:
            cred_path = os.path.join(settings.BASE_DIR, settings.FIREBASE_CRED_PATH)
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("Firebase initialized successfully")
        except Exception as e:
            print(f"Error initializing Firebase: {e}")
            raise
    
    return firestore.client()

# Initialize Firebase when module is imported
db = initialize_firebase()