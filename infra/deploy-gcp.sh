
#!/usr/bin/env bash
# End-to-end GCP deployment for Mofon'Aina:
#   - Dedicated personal GCP project (optional auto-create)
#   - Cloud SQL PostgreSQL 16 (least-privilege app user)
#   - Secret Manager (Django secret, DB password, Scheduler secret)
#   - All-in-One Cloud Run (Vue 3 PWA + Django 5 API on one HTTPS origin, scales to zero)
#   - Vertex AI (gemini-2.5-flash)
#   - Cloud Scheduler (04:00 EAT daily + 05:00-09:00 EAT hourly retry)
#
# Usage:
#   ./infra/deploy-gcp.sh guitar-coach-studio
#   # or:
#   export GCP_PROJECT_ID="guitar-coach-studio"
#   ./infra/deploy-gcp.sh
set -euo pipefail

# Always run from the monorepo root (even if invoked from inside infra/)
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

export CLOUDSDK_CORE_DISABLE_PROMPTS=1

GCP_PROJECT_ID="${GCP_PROJECT_ID:-${1:-}}"
: "${GCP_PROJECT_ID:?Pass your GCP project ID as an argument (./deploy-gcp.sh guitar-coach-studio) or export GCP_PROJECT_ID=...}"
VERTEX_PROJECT_ID="${VERTEX_PROJECT_ID:-${GCP_PROJECT_ID}}"
GCP_REGION="${GCP_REGION:-europe-west1}"
VERTEX_LOCATION="${VERTEX_LOCATION:-global}"
SERVICE_NAME="${SERVICE_NAME:-mofon-aina}"
REPO_NAME="${REPO_NAME:-mofon-aina}"
SQL_INSTANCE="${SQL_INSTANCE:-mofon-aina-pg}"
DB_NAME="${DB_NAME:-mofon_aina}"
DB_USER="${DB_USER:-mofon_app}"
IMAGE_URI="${GCP_REGION}-docker.pkg.dev/${GCP_PROJECT_ID}/${REPO_NAME}/${SERVICE_NAME}:latest"

echo "==> [1/8] Enabling required GCP APIs on project ${GCP_PROJECT_ID}..."
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  sqladmin.googleapis.com \
  cloudscheduler.googleapis.com \
  secretmanager.googleapis.com \
  aiplatform.googleapis.com \
  generativelanguage.googleapis.com \
  apikeys.googleapis.com \
  --project="${GCP_PROJECT_ID}"

ensure_secret() {
  local secret_name="$1"
  if ! gcloud secrets describe "${secret_name}" --project="${GCP_PROJECT_ID}" >/dev/null 2>&1; then
    echo "    Creating secret: ${secret_name}"
    openssl rand -hex 32 | tr -d '\n' | gcloud secrets create "${secret_name}" \
      --replication-policy="automatic" \
      --data-file=- \
      --project="${GCP_PROJECT_ID}"
  fi
}

echo "==> [2/8] Ensuring Secret Manager secrets exist..."
ensure_secret "mofon-django-secret-key"
ensure_secret "mofon-db-password"
ensure_secret "mofon-scheduler-secret"

if ! gcloud secrets describe "mofon-gemini-api-key" --project="${GCP_PROJECT_ID}" >/dev/null 2>&1; then
  echo "    Creating restricted Gemini API key in Secret Manager (mofon-gemini-api-key)..."
  KEY_NAME="$(gcloud services api-keys create \
    --display-name="mofon-aina-gemini-key" \
    --api-target=service=generativelanguage.googleapis.com \
    --project="${GCP_PROJECT_ID}" \
    --format='value(response.name)' 2>/dev/null || true)"
  if [ -n "${KEY_NAME}" ]; then
    GEMINI_KEY_VALUE="$(gcloud services api-keys get-key-string "${KEY_NAME}" --project="${GCP_PROJECT_ID}" --format='value(keyString)')"
    printf '%s' "${GEMINI_KEY_VALUE}" | gcloud secrets create "mofon-gemini-api-key" \
      --replication-policy="automatic" \
      --data-file=- \
      --project="${GCP_PROJECT_ID}"
  fi
fi

DB_PASSWORD="$(gcloud secrets versions access latest --secret=mofon-db-password --project="${GCP_PROJECT_ID}")"

echo "==> [3/8] Provisioning Cloud SQL PostgreSQL 16 (${SQL_INSTANCE})..."
if ! gcloud sql instances describe "${SQL_INSTANCE}" --project="${GCP_PROJECT_ID}" >/dev/null 2>&1; then
  gcloud sql instances create "${SQL_INSTANCE}" \
    --database-version=POSTGRES_16 \
    --edition=ENTERPRISE \
    --tier=db-f1-micro \
    --region="${GCP_REGION}" \
    --storage-type=SSD \
    --storage-size=10GB \
    --backup-start-time=02:00 \
    --project="${GCP_PROJECT_ID}"
fi

gcloud sql databases describe "${DB_NAME}" \
  --instance="${SQL_INSTANCE}" \
  --project="${GCP_PROJECT_ID}" >/dev/null 2>&1 || \
gcloud sql databases create "${DB_NAME}" \
  --instance="${SQL_INSTANCE}" \
  --project="${GCP_PROJECT_ID}"

gcloud sql users create "${DB_USER}" \
  --instance="${SQL_INSTANCE}" \
  --password="${DB_PASSWORD}" \
  --project="${GCP_PROJECT_ID}" 2>/dev/null || \
gcloud sql users set-password "${DB_USER}" \
  --instance="${SQL_INSTANCE}" \
  --password="${DB_PASSWORD}" \
  --project="${GCP_PROJECT_ID}"

CLOUD_SQL_CONNECTION_NAME="$(gcloud sql instances describe "${SQL_INSTANCE}" \
  --project="${GCP_PROJECT_ID}" \
  --format='value(connectionName)')"

echo "==> [4/8] Granting least-privilege IAM roles to Cloud Run runtime service account..."
PROJECT_NUMBER="$(gcloud projects describe "${GCP_PROJECT_ID}" --format='value(projectNumber)')"
RUN_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

for role in roles/cloudsql.client roles/secretmanager.secretAccessor; do
  gcloud projects add-iam-policy-binding "${GCP_PROJECT_ID}" \
    --member="serviceAccount:${RUN_SA}" \
    --role="${role}" \
    --quiet >/dev/null
done
gcloud projects add-iam-policy-binding "${VERTEX_PROJECT_ID}" \
  --member="serviceAccount:${RUN_SA}" \
  --role="roles/aiplatform.user" \
  --quiet >/dev/null

echo "==> [5/8] Ensuring Artifact Registry repository exists..."
gcloud artifacts repositories describe "${REPO_NAME}" \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" >/dev/null 2>&1 || \
gcloud artifacts repositories create "${REPO_NAME}" \
  --repository-format=docker \
  --location="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}"

echo "==> [6/8] Building all-in-one Vue PWA + Django container via Cloud Build..."
gcloud builds submit . \
  --config=cloudbuild.yaml \
  --substitutions="_IMAGE_URI=${IMAGE_URI}" \
  --project="${GCP_PROJECT_ID}"

GEMINI_SECRET_ARG=""
if gcloud secrets describe "mofon-gemini-api-key" --project="${GCP_PROJECT_ID}" >/dev/null 2>&1; then
  GEMINI_SECRET_ARG=",GEMINI_API_KEY=mofon-gemini-api-key:latest"
fi

echo "==> [7/8] Deploying all-in-one service to Cloud Run (scales to zero)..."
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
  --add-cloudsql-instances="${CLOUD_SQL_CONNECTION_NAME}" \
  --set-env-vars="DJANGO_DEBUG=false,CLOUD_SQL_CONNECTION_NAME=${CLOUD_SQL_CONNECTION_NAME},POSTGRES_DB=${DB_NAME},POSTGRES_USER=${DB_USER},GCP_PROJECT_ID=${VERTEX_PROJECT_ID},GCP_LOCATION=${VERTEX_LOCATION},GEMINI_MODEL=gemini-3-flash-preview,PASTOR_AI_MODE=auto,MANA_SOURCE_URL=https://apimana.mana-isanandro.fr/api/daily-mana-html" \
  --set-secrets="DJANGO_SECRET_KEY=mofon-django-secret-key:latest,POSTGRES_PASSWORD=mofon-db-password:latest,SCHEDULER_SECRET=mofon-scheduler-secret:latest${GEMINI_SECRET_ARG}"

SERVICE_URL="$(gcloud run services describe "${SERVICE_NAME}" \
  --region="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --format='value(status.url)')"
DETERMINISTIC_URL="https://${SERVICE_NAME}-${PROJECT_NUMBER}.${GCP_REGION}.run.app"

echo "==> Locking ALLOWED_HOSTS & CSRF_TRUSTED_ORIGINS to ${SERVICE_URL} and ${DETERMINISTIC_URL}..."
gcloud run services update "${SERVICE_NAME}" \
  --region="${GCP_REGION}" \
  --project="${GCP_PROJECT_ID}" \
  --update-env-vars="APP_ORIGIN=${SERVICE_URL}|${DETERMINISTIC_URL}"

echo "==> [8/8] Configuring Cloud Scheduler jobs (04:00 EAT daily + 05:00-09:00 EAT retry)..."
SCHEDULER_SECRET_VALUE="$(gcloud secrets versions access latest \
  --secret=mofon-scheduler-secret \
  --project="${GCP_PROJECT_ID}")"

upsert_scheduler_job() {
  local job_name="$1"
  local schedule="$2"
  if gcloud scheduler jobs describe "${job_name}" --location="${GCP_REGION}" --project="${GCP_PROJECT_ID}" >/dev/null 2>&1; then
    gcloud scheduler jobs update http "${job_name}" \
      --location="${GCP_REGION}" \
      --project="${GCP_PROJECT_ID}" \
      --schedule="${schedule}" \
      --time-zone="Indian/Antananarivo" \
      --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
      --http-method=POST \
      --update-headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
      --message-body="{}"
  else
    gcloud scheduler jobs create http "${job_name}" \
      --location="${GCP_REGION}" \
      --project="${GCP_PROJECT_ID}" \
      --schedule="${schedule}" \
      --time-zone="Indian/Antananarivo" \
      --uri="${SERVICE_URL}/api/internal/scrape-mana/" \
      --http-method=POST \
      --headers="X-Scheduler-Secret=${SCHEDULER_SECRET_VALUE},Content-Type=application/json" \
      --message-body="{}"
  fi
}

upsert_scheduler_job "mofon-scrape-mana-daily" "0 4 * * *"
upsert_scheduler_job "mofon-scrape-mana-retry" "0 5-9 * * *"

echo ""
echo "============================================================"
echo " Mofon'Aina is LIVE!"
echo " Primary URL: ${DETERMINISTIC_URL}"
echo " Service URL: ${SERVICE_URL}"
echo "============================================================"
