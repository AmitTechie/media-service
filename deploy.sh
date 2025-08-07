#!/bin/bash

# Set variables
PROJECT_ID="animated-bay-442014-s2"
SERVICE_NAME="media-service"
REGION="asia-south1"

echo "🚀 Deploying Media Service to Cloud Run..."

# Build and deploy
gcloud run deploy $SERVICE_NAME \
  --source . \
  --region $REGION \
  --project $PROJECT_ID \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --concurrency 80 \
  --max-instances 10 \
  --set-env-vars "ENV=prod" \
  --set-env-vars "GOOGLE_CLOUD_PROJECT=$PROJECT_ID" \
  --set-env-vars "GCS_BUCKET=content-house-store" \
  --set-env-vars "OPENAI_API_KEY=$OPENAI_API_KEY" \
  --set-env-vars "PERSPECTIVE_API_KEY=$PERSPECTIVE_API_KEY" \
  --set-env-vars "GOOGLE_TRANSLATION_API_KEY=$GOOGLE_TRANSLATION_API_KEY"

echo "✅ Media Service deployment completed!" 