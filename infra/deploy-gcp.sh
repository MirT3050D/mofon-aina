#!/usr/bin/env bash
# Deploy Mofon'Aina Django API to Google Cloud Run and configure Cloud Scheduler
# Usage:
#   export GCP_PROJECT_ID="your-project-id"
#   export GCP_REGION="europe-west1"
#   export VERTEX_LOCATION="us-central1"
#   ./infra/deploy-gcp.sh
set -euo pipefail

: "${GCP_PROJECT_ID:?Set GCP_PROJECT_ID}"
GCP_REGION="${GCP_REGION:-europe-west1}"
VERTEX_LOCATION="${VERTEX_LOCATION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-mofon-aina-api}"
REPO_NAME="${REPO_NAME:-mofon-aina}"
IMAGE_URI="${GCP_REGION}-docker.pkg.dev/${GCP_PROJECT_ID}/${REPO_NAME}/${SERVICE_NAME}:latest"

echo "==> Enabling required GCP APIs..."
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  cloudscheduler.googleapis.com \
  secretmanager.googleapis.com \
  aiplatform.googleapis.com \
  --project="${GCP_PROJECT_ID}"

echo "==> Ensuring Artifact Registry repository exists..."
gcloud artifacts repositories describe "${REPO_NAME}" \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" >/dev/null 2>&1 || \
gcloud artifacts repositories create "${REPO_NAME}" \
  --repository-format=docker \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}"

echo "==> Building container image via Cloud Build..."
gcloud builds submit ./backend \
  --tag="${IMAGE_URI}" \
  --project="${GCP_PROJECT_ID}"

echo "==> Deploying to Cloud Run (scales to zero to preserve GCP credits)..."
# Secrets MUST be stored in GCP Secret Manager:
#   mofon-django-secret-key, mofon-database-url, mofon-scheduler-secret
gcloud run deploy "${SERVICE_NAME}" \
  --image="${IMAGE_URI}" \
  --region="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --platform=managed \
  --allow-unauthenticated \
  --min-instances=0 \
  --max-instances=5 \
  --memory=512Mi \
  --cpu=1 \
  --set-env-vars="DJANGO_DEBUG=false,GCP_PROJECT_ID=${GCP_PROJECT_ID},GCP_LOCATION=${VERTEX_LOCATION},GEMINI_MODEL=gemini-2.5-flash,PASTOR_AI_MODE=vertex,MANA_SOURCE_URL=https://www.mana-isanandro.fr/" \
  --set-secrets="DJANGO_SECRET_KEY=mofon-django-secret-key:latest,DATABASE_URL=mofon-database-url:latest,SCHEDULER_SECRET=mofon-scheduler-secret:latest"

SERVICE_URL="$(gcloud run services describe "${SERVICE_NAME}" \
  --region="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --format='value(status.url)')"

echo "==> Deployed API URL: ${SERVICE_URL}"

SCHEDULER_SECRET_VALUE="$(gcloud secrets versions access latest \
  --secret=mofon-scheduler-secret \
  --project="${GCP_PROJECT_ID}")"

echo "==> Creating Cloud Scheduler primary daily job (04:00 EAT)..."
gcloud scheduler jobs create http mofon-scrape-mana-daily \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --schedule="0 4 * * *" \
  --time-zone="Indian/Antananarivo" \
  --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
  --http-method=POST \
  --headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
  --message-body="{}" \
  || gcloud scheduler jobs update http mofon-scrape-mana-daily \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --schedule="0 4 * * *" \
  --time-zone="Indian/Antananarivo" \
  --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
  --http-method=POST \
  --headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
  --message-body="{}"

echo "==> Creating Cloud Scheduler hourly retry job (05:00-09:00 EAT)..."
gcloud scheduler jobs create http mofon-scrape-mana-retry \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --schedule="0 5-9 * * *" \
  --time-zone="Indian/Antananarivo" \
  --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
  --http-method=POST \
  --headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
  --message-body="{}" \
  || gcloud scheduler jobs update http mofon-scrape-mana-retry \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --schedule="0 5-9 * * *" \
  --time-zone="Indian/Antananarivo" \
  --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
  --http-method=POST \
  --headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
  --message-body="{}"

echo "==> Done! Remember to set DJANGO_ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, and CSRF_TRUSTED_ORIGINS on Cloud Run."
