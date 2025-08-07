# Media Service Deployment Guide

This guide explains how to deploy the Media Service to Google Cloud Platform using CI/CD.

## Prerequisites

1. **Google Cloud Project**: `animated-bay-442014-s2`
2. **Service Account**: With necessary permissions for Cloud Run and Container Registry
3. **GitHub Repository**: With secrets configured

## Required GitHub Secrets

Configure these secrets in your GitHub repository settings:

### `GCP_SA_KEY`
- Google Cloud Service Account JSON key
- Must have permissions for:
  - Cloud Run Admin
  - Storage Admin
  - Container Registry Admin

### `OPENAI_API_KEY`
- Your OpenAI API key for text processing features

### `PERSPECTIVE_API_KEY`
- Google Perspective API key for content moderation

### `GOOGLE_TRANSLATION_API_KEY`
- Google Translation API key for translation features

## Environment Configuration

### Production Environment Variables
The service automatically configures these for production:

- `ENV=prod`
- `GOOGLE_CLOUD_PROJECT=animated-bay-442014-s2`
- `GCS_BUCKET=content-house-store`
- `PORT=8080`

### Service Configuration
- **Memory**: 2Gi (suitable for media processing)
- **CPU**: 2 cores
- **Timeout**: 300 seconds
- **Concurrency**: 80
- **Max Instances**: 10
- **Region**: asia-south1

## Deployment Methods

### 1. Automatic Deployment (Recommended)
Push to the `main` branch to trigger automatic deployment:

```bash
git add .
git commit -m "Update media service"
git push origin main
```

The GitHub Actions workflow will:
1. Build the Docker image
2. Push to Google Container Registry
3. Deploy to Cloud Run

### 2. Manual Deployment
Use the deployment script:

```bash
# Set environment variables
export OPENAI_API_KEY="your_openai_key"
export PERSPECTIVE_API_KEY="your_perspective_key"
export GOOGLE_TRANSLATION_API_KEY="your_translation_key"

# Deploy
./deploy.sh
```

### 3. Direct gcloud Command
```bash
gcloud run deploy media-service \
  --source . \
  --region asia-south1 \
  --project animated-bay-442014-s2 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --concurrency 80 \
  --max-instances 10 \
  --set-env-vars "ENV=prod" \
  --set-env-vars "GOOGLE_CLOUD_PROJECT=animated-bay-442014-s2" \
  --set-env-vars "GCS_BUCKET=content-house-store" \
  --set-env-vars "OPENAI_API_KEY=$OPENAI_API_KEY" \
  --set-env-vars "PERSPECTIVE_API_KEY=$PERSPECTIVE_API_KEY" \
  --set-env-vars "GOOGLE_TRANSLATION_API_KEY=$GOOGLE_TRANSLATION_API_KEY"
```

## Service URLs

After deployment, your service will be available at:
- **Production URL**: `https://media-service-xxxxx-xx.a.run.app`
- **Health Check**: `https://media-service-xxxxx-xx.a.run.app/health`
- **API Documentation**: `https://media-service-xxxxx-xx.a.run.app/docs`

## Monitoring

### Health Checks
The service includes health checks that monitor:
- Application startup
- API endpoint availability
- Memory and CPU usage

### Logs
View logs in Google Cloud Console:
```bash
gcloud logs read "resource.type=cloud_run_revision AND resource.labels.service_name=media-service" --limit=50
```

## Troubleshooting

### Common Issues

1. **Build Failures**
   - Check Dockerfile syntax
   - Verify requirements.txt dependencies
   - Ensure all files are properly copied

2. **Runtime Errors**
   - Check environment variables are set
   - Verify API keys are valid
   - Check Google Cloud permissions

3. **Memory Issues**
   - Increase memory allocation if needed
   - Optimize image processing operations

### Debug Commands
```bash
# Check service status
gcloud run services describe media-service --region=asia-south1

# View recent logs
gcloud logs read "resource.type=cloud_run_revision AND resource.labels.service_name=media-service" --limit=10

# Test health endpoint
curl https://media-service-xxxxx-xx.a.run.app/health
```

## Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **Service Account**: Use least privilege principle
3. **Network**: Consider VPC connector for private resources
4. **Secrets**: Use Google Secret Manager for sensitive data

## Cost Optimization

1. **Instance Scaling**: Adjust max-instances based on traffic
2. **Memory/CPU**: Monitor usage and optimize allocation
3. **Region**: Choose closest region to users
4. **Concurrency**: Balance between performance and cost 