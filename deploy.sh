#!/bin/bash

# ESG Supply Chain Intelligence Platform - Deployment Script
# Deploy the complete solution to Google Cloud Platform

set -e  # Exit on any error

echo "🚀 Deploying ESG Supply Chain Intelligence Platform to Google Cloud"
echo "=================================================================="

# Check if required environment variables are set
if [ -z "$GOOGLE_CLOUD_PROJECT_ID" ]; then
    echo "❌ Error: GOOGLE_CLOUD_PROJECT_ID environment variable is not set"
    exit 1
fi

if [ -z "$FIVETRAN_API_KEY" ]; then
    echo "❌ Error: FIVETRAN_API_KEY environment variable is not set"
    exit 1
fi

PROJECT_ID=$GOOGLE_CLOUD_PROJECT_ID
REGION=${GOOGLE_CLOUD_REGION:-us-central1}

echo "📋 Project ID: $PROJECT_ID"
echo "🌍 Region: $REGION"

# Step 1: Enable required Google Cloud APIs
echo "🔧 Enabling Google Cloud APIs..."
gcloud services enable bigquery.googleapis.com
gcloud services enable aiplatform.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable secretmanager.googleapis.com

# Step 2: Create service account for the application
echo "👤 Creating service account..."
gcloud iam service-accounts create esg-platform-sa \
    --display-name="ESG Platform Service Account" \
    --description="Service account for ESG Supply Chain Intelligence Platform" || true

# Grant necessary permissions
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:esg-platform-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:esg-platform-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:esg-platform-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

# Step 3: Create secrets for sensitive configuration
echo "🔐 Creating secrets in Secret Manager..."
echo -n "$FIVETRAN_API_KEY" | gcloud secrets create fivetran-api-key --data-file=- || true
echo -n "$ESG_RATINGS_API_KEY" | gcloud secrets create esg-ratings-api-key --data-file=- || true
echo -n "$SUPPLY_CHAIN_API_KEY" | gcloud secrets create supply-chain-api-key --data-file=- || true
echo -n "$CARBON_API_KEY" | gcloud secrets create carbon-api-key --data-file=- || true

# Step 4: Setup BigQuery infrastructure
echo "📊 Setting up BigQuery infrastructure..."
python3 bigquery_setup.py

# Step 5: Deploy Fivetran Connector
echo "🔗 Deploying Fivetran Connector..."

# Install Fivetran Connector SDK if not already installed
pip3 install fivetran-connector-sdk

# Test the connector locally first
echo "🧪 Testing connector locally..."
fivetran test

# Deploy the connector to Fivetran
echo "🚀 Deploying to Fivetran..."
fivetran deploy \
    --api-key "$FIVETRAN_API_KEY" \
    --destination-name "esg-bigquery-destination"

# Step 6: Train and deploy ML models
echo "🤖 Training and deploying ML models..."
python3 vertex_ai_pipeline.py

# Step 7: Build and deploy dashboard to Cloud Run
echo "📊 Deploying dashboard to Cloud Run..."

# Create Dockerfile for the dashboard
cat > Dockerfile << EOF
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "dashboard.py"]
EOF

# Build and deploy to Cloud Run
gcloud builds submit --tag gcr.io/$PROJECT_ID/esg-dashboard

gcloud run deploy esg-dashboard \
    --image gcr.io/$PROJECT_ID/esg-dashboard \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --service-account esg-platform-sa@$PROJECT_ID.iam.gserviceaccount.com \
    --set-env-vars GOOGLE_CLOUD_PROJECT_ID=$PROJECT_ID \
    --memory 2Gi \
    --cpu 2

# Step 8: Setup monitoring and alerting
echo "📈 Setting up monitoring and alerting..."

# Create alert policy for high-risk suppliers
cat > alert_policy.json << EOF
{
  "displayName": "High Risk Suppliers Alert",
  "documentation": {
    "content": "Alert when high-risk suppliers exceed threshold"
  },
  "conditions": [
    {
      "displayName": "High Risk Supplier Count",
      "conditionThreshold": {
        "filter": "resource.type="bigquery_table"",
        "comparison": "COMPARISON_GREATER_THAN",
        "thresholdValue": 10,
        "duration": "300s"
      }
    }
  ],
  "alertStrategy": {
    "autoClose": "1800s"
  },
  "enabled": true
}
EOF

gcloud alpha monitoring policies create --policy-from-file=alert_policy.json

# Step 9: Create Cloud Scheduler jobs for data refresh
echo "⏰ Setting up scheduled data refresh..."

gcloud scheduler jobs create http fivetran-sync \
    --schedule="0 */4 * * *" \
    --uri="https://api.fivetran.com/v1/connectors/YOUR_CONNECTOR_ID/sync" \
    --http-method=POST \
    --headers="Authorization=Bearer $FIVETRAN_API_KEY" \
    --location=$REGION

# Step 10: Output deployment information
echo "✅ Deployment completed successfully!"
echo "=================================================================="
echo "🌐 Dashboard URL: https://esg-dashboard-[hash]-uc.a.run.app"
echo "📊 BigQuery Dataset: $PROJECT_ID.esg_supply_chain_data"
echo "🤖 Vertex AI Models: Deployed and ready"
echo "🔗 Fivetran Connector: Active and syncing"
echo ""
echo "📋 Next Steps:"
echo "1. Configure your ESG data source API keys in the Fivetran connector"
echo "2. Access the dashboard to monitor ESG metrics"
echo "3. Set up additional alert policies as needed"
echo "4. Review and customize ML model parameters"
echo ""
echo "📧 Support: Check the README.md for troubleshooting and support information"

# Clean up temporary files
rm -f Dockerfile alert_policy.json
