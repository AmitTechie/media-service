"""
Configuration for Media Service
Environment-specific settings for development, test, and production
"""

import os
from google.oauth2 import service_account
from google.cloud import storage

# Load environment variables
ENV = os.getenv("ENV", "local")

# Environment-specific configuration
if ENV == "prod":
    GCS_BUCKET = "content-house-store"
    # In production (Cloud Run), use default credentials
    try:
        # Try to use service account credentials if available
        FIREBASE_CRED = service_account.Credentials.from_service_account_file(
            os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        )
        print("PROD: Using service account credentials")
    except:
        # Fallback to default credentials (Cloud Run service account)
        FIREBASE_CRED = None
        print("PROD: Using default credentials")
else:
    # Development and test environments
    GCS_BUCKET = "content-house-store-test"
    try:
        # Try to use service account credentials if available
        FIREBASE_CRED = service_account.Credentials.from_service_account_file(
            os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        )
        print(f"{ENV.upper()}: Using service account credentials")
    except:
        # Fallback to default credentials
        FIREBASE_CRED = None
        print(f"{ENV.upper()}: Using default credentials")

# Initialize Google Cloud Storage client
try:
    if FIREBASE_CRED:
        storage_client = storage.Client(credentials=FIREBASE_CRED)
    else:
        storage_client = storage.Client()
    bucket = storage_client.bucket(GCS_BUCKET)
    print(f"✅ Google Cloud Storage initialized with bucket: {GCS_BUCKET}")
except Exception as e:
    print(f"❌ Error initializing Google Cloud Storage: {e}")
    storage_client = None
    bucket = None

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8080"))

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT", "animated-bay-442014-s2")

# Other API Keys
PERSPECTIVE_API_KEY = os.getenv("PERSPECTIVE_API_KEY")
GOOGLE_TRANSLATION_API_KEY = os.getenv("GOOGLE_TRANSLATION_API_KEY") 