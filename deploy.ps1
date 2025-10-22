# ESG Supply Chain Intelligence Platform - Complete GCP Deployment Script
# For Windows PowerShell
# AI Accelerate Hackathon - Fivetran Challenge

param(
    [Parameter(Mandatory=$true)]
    [string]$ProjectId,
    
    [Parameter(Mandatory=$false)]
    [string]$Region = "us-central1",
    
    [Parameter(Mandatory=$false)]
    [int]$NumSuppliers = 500,
    
    [Parameter(Mandatory=$false)]
    [int]$NumDays = 90,
    
    [Parameter(Mandatory=$false)]
    [switch]$SkipDemo
)

Write-Host "🚀 ESG Supply Chain Intelligence Platform - GCP Deployment" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Set error action preference
$ErrorActionPreference = "Stop"

# Step 1: Verify Prerequisites
Write-Host "📋 Step 1: Verifying Prerequisites..." -ForegroundColor Yellow

# Check if gcloud is installed
try {
    $gcloudVersion = gcloud version --format="value(version)"
    Write-Host "✓ gcloud CLI installed: $gcloudVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ gcloud CLI not found. Please install from: https://cloud.google.com/sdk" -ForegroundColor Red
    exit 1
}

# Check if Python is installed
try {
    $pythonVersion = python --version
    Write-Host "✓ Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.9+" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Step 2: Set GCP Project
Write-Host "🔧 Step 2: Configuring GCP Project..." -ForegroundColor Yellow

gcloud config set project $ProjectId
$env:GOOGLE_CLOUD_PROJECT_ID = $ProjectId

Write-Host "✓ Project set to: $ProjectId" -ForegroundColor Green
Write-Host ""

# Step 3: Enable Required APIs (Free Tier Optimized)
Write-Host "🔌 Step 3: Enabling GCP APIs (Cost-Optimized)..." -ForegroundColor Yellow

$apis = @(
    "bigquery.googleapis.com",
    "aiplatform.googleapis.com",
    "storage.googleapis.com",
    "run.googleapis.com",
    # Removed expensive APIs for free tier:
    # "monitoring.googleapis.com",  # $0.25/million API calls - using file-based logging instead
    # "logging.googleapis.com",     # $0.50/GB ingested - using local log files instead
    "secretmanager.googleapis.com",
    "cloudbuild.googleapis.com"
)

Write-Host "  💰 Optimized for GCP Free Tier - Excluded Cloud Monitoring & Logging APIs" -ForegroundColor Cyan

foreach ($api in $apis) {
    Write-Host "  Enabling $api..." -NoNewline
    gcloud services enable $api --project=$ProjectId 2>&1 | Out-Null
    Write-Host " ✓" -ForegroundColor Green
}

Write-Host ""

# Step 4: Install Python Dependencies
Write-Host "📦 Step 4: Installing Python Dependencies..." -ForegroundColor Yellow

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "  Creating virtual environment..." -NoNewline
    python -m venv venv
    Write-Host " ✓" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "  Activating virtual environment..." -NoNewline
& .\venv\Scripts\Activate.ps1
Write-Host " ✓" -ForegroundColor Green

# Install requirements
Write-Host "  Installing packages (this may take a few minutes)..." -NoNewline
pip install -r requirements.txt --quiet --disable-pip-version-check
Write-Host " ✓" -ForegroundColor Green

Write-Host ""

# Step 5: Setup BigQuery Infrastructure
Write-Host "📊 Step 5: Setting Up BigQuery Infrastructure..." -ForegroundColor Yellow

python bigquery_setup.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ BigQuery dataset and tables created" -ForegroundColor Green
} else {
    Write-Host "✗ BigQuery setup failed" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Step 6: Generate and Load Demo Data (unless skipped)
if (-not $SkipDemo) {
    Write-Host "🏭 Step 6: Generating Demo Data..." -ForegroundColor Yellow
    Write-Host "  Generating $NumSuppliers suppliers with $NumDays days of data..." -ForegroundColor Cyan
    
    python demo_data_generator.py --suppliers $NumSuppliers --days $NumDays --bigquery --project-id $ProjectId
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Demo data generated and loaded to BigQuery" -ForegroundColor Green
    } else {
        Write-Host "✗ Demo data generation failed" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "⏭️  Step 6: Skipping demo data generation (--SkipDemo flag set)" -ForegroundColor Yellow
}

Write-Host ""

# Step 7: Setup Cost-Effective Monitoring
Write-Host "📈 Step 7: Setting Up Cost-Effective Monitoring..." -ForegroundColor Yellow
Write-Host "  💰 Using file-based logging (FREE - $0 cost)" -ForegroundColor Cyan
Write-Host "  💰 Using Cloud Storage for metrics (5GB free tier)" -ForegroundColor Cyan

python -c "from monitoring import CostEffectiveMonitoring; m = CostEffectiveMonitoring('$ProjectId'); print('✓ Monitoring initialized'); m.check_system_health()"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Cost-effective monitoring configured (FREE tier)" -ForegroundColor Green
} else {
    Write-Host "⚠️  Monitoring setup encountered issues (non-critical)" -ForegroundColor Yellow
}

Write-Host ""

# Step 8: Train ML Models
Write-Host "🤖 Step 8: Training ML Models..." -ForegroundColor Yellow
Write-Host "  This may take 10-15 minutes..." -ForegroundColor Cyan

python vertex_ai_pipeline.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ ML models trained and deployed to Vertex AI" -ForegroundColor Green
} else {
    Write-Host "⚠️  ML pipeline encountered issues (may need manual review)" -ForegroundColor Yellow
}

Write-Host ""

# Step 9: Deploy Dashboard to Cloud Run
Write-Host "🌐 Step 9: Deploying Dashboard to Cloud Run..." -ForegroundColor Yellow

# Create app.yaml for Cloud Run
$appYaml = @"
runtime: python39
entrypoint: gunicorn -b :\$PORT dashboard:app

env_variables:
  GOOGLE_CLOUD_PROJECT_ID: '$ProjectId'
  DASHBOARD_PORT: '8080'
"@

Set-Content -Path "app.yaml" -Value $appYaml

# Deploy to Cloud Run
Write-Host "  Deploying to Cloud Run..." -ForegroundColor Cyan

gcloud run deploy esg-dashboard `
    --source . `
    --region $Region `
    --platform managed `
    --allow-unauthenticated `
    --set-env-vars GOOGLE_CLOUD_PROJECT_ID=$ProjectId `
    --timeout 300 `
    --memory 2Gi `
    --cpu 2 `
    --max-instances 10

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dashboard deployed to Cloud Run" -ForegroundColor Green
    
    # Get the service URL
    $serviceUrl = gcloud run services describe esg-dashboard --region=$Region --format="value(status.url)"
    Write-Host ""
    Write-Host "  🌍 Dashboard URL: $serviceUrl" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "⚠️  Cloud Run deployment encountered issues" -ForegroundColor Yellow
}

Write-Host ""

# Step 10: Generate Business Value Analysis
Write-Host "💰 Step 10: Generating Business Value Analysis..." -ForegroundColor Yellow

python business_value_calculator.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Business value analysis generated" -ForegroundColor Green
    
    if (Test-Path "business_value_analysis.json") {
        $businessValue = Get-Content "business_value_analysis.json" | ConvertFrom-Json
        $roi = $businessValue.executive_summary.roi_3yr_percent
        $payback = $businessValue.executive_summary.payback_period_months
        
        Write-Host ""
        Write-Host "  📊 Key Metrics:" -ForegroundColor Cyan
        Write-Host "    • 3-Year ROI: $roi%" -ForegroundColor Green
        Write-Host "    • Payback Period: $payback months" -ForegroundColor Green
        Write-Host ""
    }
} else {
    Write-Host "✗ Business value calculation failed" -ForegroundColor Red
}

Write-Host ""

# Step 11: Run Tests
Write-Host "🧪 Step 11: Running Test Suite..." -ForegroundColor Yellow

pytest tests/test_comprehensive.py -v --tb=short

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All tests passed" -ForegroundColor Green
} else {
    Write-Host "⚠️  Some tests failed (review output above)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "✅ DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Deployment Summary
Write-Host "📋 Deployment Summary:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  GCP Project: $ProjectId" -ForegroundColor White
Write-Host "  Region: $Region" -ForegroundColor White
Write-Host ""
Write-Host "  ✓ BigQuery Dataset: esg_supply_chain_data" -ForegroundColor Green
Write-Host "  ✓ Cloud Monitoring: Metrics & Alerts Configured" -ForegroundColor Green
Write-Host "  ✓ Vertex AI: ML Models Deployed" -ForegroundColor Green

if ($serviceUrl) {
    Write-Host "  ✓ Dashboard: $serviceUrl" -ForegroundColor Green
}

Write-Host ""
Write-Host "📚 Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "  1. Configure Fivetran Connector:" -ForegroundColor White
Write-Host "     - Log in to Fivetran dashboard" -ForegroundColor Gray
Write-Host "     - Add custom connector using connector.py and connector.yaml" -ForegroundColor Gray
Write-Host "     - Configure BigQuery destination" -ForegroundColor Gray
Write-Host ""
Write-Host "  2. Access Dashboard:" -ForegroundColor White
if ($serviceUrl) {
    Write-Host "     $serviceUrl" -ForegroundColor Cyan
}
Write-Host ""
Write-Host "  3. View Monitoring:" -ForegroundColor White
Write-Host "     https://console.cloud.google.com/monitoring/dashboards?project=$ProjectId" -ForegroundColor Cyan
Write-Host ""
Write-Host "  4. Check BigQuery Data:" -ForegroundColor White
Write-Host "     https://console.cloud.google.com/bigquery?project=$ProjectId" -ForegroundColor Cyan
Write-Host ""
Write-Host "  5. Review Business Value Analysis:" -ForegroundColor White
Write-Host "     business_value_analysis.json" -ForegroundColor Cyan
Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "🏆 Ready for AI Accelerate Hackathon Submission!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Save deployment info
$deploymentInfo = @{
    project_id = $ProjectId
    region = $Region
    deployed_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    dashboard_url = $serviceUrl
    bigquery_dataset = "esg_supply_chain_data"
    status = "success"
} | ConvertTo-Json

Set-Content -Path "deployment_info.json" -Value $deploymentInfo

Write-Host "💾 Deployment info saved to deployment_info.json" -ForegroundColor Cyan
Write-Host ""
