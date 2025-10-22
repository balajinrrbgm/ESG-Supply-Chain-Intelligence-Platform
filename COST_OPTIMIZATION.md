# 💰 GCP Free Tier Optimization Guide

## ESG Supply Chain Intelligence Platform - Cost-Effective Deployment

**Target**: Deploy production-grade platform within GCP Free Tier limits  
**Monthly Cost**: $0-$50 (vs $175-560 with all services)  
**Savings**: Up to 100% using free tier optimization

---

## 🎯 Cost Optimization Strategy

### ❌ Removed Expensive Services

| Service | Original Cost | Replacement | New Cost |
|---------|---------------|-------------|----------|
| Cloud Monitoring API | $0.25/million calls | File-based logging | **$0** |
| Cloud Logging API | $0.50/GB ingested | Local log files | **$0** |
| **Total Savings** | **$30-80/month** | - | **$0** |

### ✅ Free Tier Services Used

| Service | Free Tier Limit | Our Usage | Cost |
|---------|----------------|-----------|------|
| BigQuery Storage | 10GB | ~2GB | **$0** |
| BigQuery Queries | 1TB/month | ~100GB/month | **$0** |
| Cloud Storage | 5GB | ~2GB (logs/metrics) | **$0** |
| Cloud Run | 2M requests/month | ~50K/month | **$0** |
| Vertex AI Training | Limited free | 2 models | **$0-10** |
| Cloud Build | 120 min/day | ~10 min/deploy | **$0** |

---

## 🔧 Implementation Changes

### 1. Monitoring System (Was: Cloud Monitoring API)

**Old Approach** (Expensive):
```python
from google.cloud import monitoring_v3
metrics_client = monitoring_v3.MetricServiceClient()  # $0.25/million calls
```

**New Approach** (FREE):
```python
from monitoring import CostEffectiveMonitoring
monitoring = CostEffectiveMonitoring(project_id)  # $0 cost

# File-based logging with rotation
monitoring.setup_file_logging()  # logs/esg_platform.log

# JSON metrics storage
monitoring.log_metric("data_sync", "records_synced", 1000)  # FREE

# Upload to Cloud Storage daily
monitoring.upload_metrics_to_storage()  # 5GB free
```

**Features**:
- ✅ Rotating file logs (10MB max, 5 backups)
- ✅ JSON metrics storage
- ✅ Cloud Storage backups (5GB free)
- ✅ BigQuery native monitoring
- ✅ Email alerts via logs

**Cost**: **$0/month**

### 2. Logging System (Was: Cloud Logging API)

**Old Approach** (Expensive):
```python
from google.cloud import logging as cloud_logging
logging_client = cloud_logging.Client()  # $0.50/GB
```

**New Approach** (FREE):
```python
import logging
from logging.handlers import RotatingFileHandler

# File-based logging
handler = RotatingFileHandler('logs/esg_platform.log', maxBytes=10*1024*1024, backupCount=5)
logging.basicConfig(handlers=[handler])  # $0 cost
```

**Features**:
- ✅ Structured logging to files
- ✅ Automatic log rotation
- ✅ Error tracking
- ✅ Daily reports
- ✅ Cloud Storage backups

**Cost**: **$0/month**

### 3. Metrics Storage (Was: Cloud Monitoring)

**Old Approach** (Expensive):
```python
# Write to Cloud Monitoring
series = monitoring_v3.TimeSeries()  # API calls cost money
```

**New Approach** (FREE):
```python
# Write to JSON file
metrics = {
    "timestamp": datetime.utcnow().isoformat(),
    "metric_name": "records_synced",
    "value": 1000
}
json.dump(metrics, open('logs/metrics.json', 'w'))  # FREE
```

**Storage Options**:
1. Local JSON files (FREE, immediate)
2. Cloud Storage daily upload (5GB free)
3. BigQuery table (10GB free)

**Cost**: **$0/month**

---

## 📊 Updated Architecture

### Cost-Effective Data Flow

```
┌─────────────────┐
│  Fivetran       │ → Custom connector (SDK - FREE)
│  Connector      │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   BigQuery      │ → 10GB storage FREE, 1TB queries/month FREE
│  Data Warehouse │    Estimated usage: 2GB storage, 100GB queries
└────────┬────────┘    Cost: $0/month
         │
         ↓
┌─────────────────┐
│   Vertex AI     │ → Limited free tier for training
│   ML Pipeline   │    2 models/month
└────────┬────────┘    Cost: $0-10/month
         │
         ↓
┌─────────────────┐
│   Cloud Run     │ → 2M requests/month FREE
│   Dashboard     │    Estimated: 50K requests/month
└────────┬────────┘    Cost: $0/month
         │
         ↓
┌─────────────────┐
│  File-Based     │ → Rotating log files (10MB max)
│  Logging        │    JSON metrics storage
│  (NEW!)         │    Cloud Storage backups (5GB FREE)
└─────────────────┘    Cost: $0/month
```

### Monitoring Flow (Cost-Optimized)

```
Application Logs
      ↓
File Logger (Rotating) → logs/esg_platform.log (FREE)
      ↓
Daily Upload → Cloud Storage (5GB free tier)
      ↓
Long-term Storage → BigQuery (10GB free tier)
```

---

## 💡 Best Practices for Free Tier

### 1. BigQuery Optimization

**Partitioning** (Reduces query costs):
```sql
CREATE TABLE supply_chain_data
PARTITION BY DATE(timestamp)  -- Query only needed dates
CLUSTER BY supplier_id        -- Further optimize queries
```

**Query Optimization**:
```sql
-- ❌ Bad: Scans entire table
SELECT * FROM supply_chain_data

-- ✅ Good: Scans only needed partition
SELECT * FROM supply_chain_data
WHERE DATE(timestamp) = CURRENT_DATE()
```

**Free Tier Limits**:
- Storage: 10GB (we use ~2GB)
- Queries: 1TB/month (we use ~100GB)

### 2. Cloud Storage Optimization

**Lifecycle Rules** (Auto-delete old logs):
```python
# Delete logs older than 30 days
bucket.add_lifecycle_delete_rule(age=30)
```

**Regional Storage** (Cheaper):
```python
# Use regional bucket (vs multi-regional)
bucket = client.create_bucket(
    bucket_name,
    location="us-central1"  # Regional
)
```

**Free Tier Limits**:
- Storage: 5GB (we use ~2GB for logs/metrics)
- Operations: 5,000 Class A/month (we use ~300)

### 3. Cloud Run Optimization

**Request Limits**:
```yaml
# Optimize container resources
resources:
  limits:
    cpu: "1"
    memory: "512Mi"  # Minimum needed
```

**Concurrency**:
```yaml
# Max concurrent requests per instance
containerConcurrency: 80  # Default, no extra cost
```

**Free Tier Limits**:
- Requests: 2M/month (we use ~50K)
- CPU: 180K vCPU-seconds
- Memory: 360K GiB-seconds

### 4. Vertex AI Optimization

**Training Optimization**:
```python
# Use smaller instance for training
training_job.run(
    machine_type="n1-standard-4",  # Cheaper than n1-standard-8
    accelerator_count=0             # No GPUs needed
)
```

**Batch Predictions** (vs Online):
```python
# Use batch predictions (cheaper than online endpoint)
batch_job = model.batch_predict(...)  # $0.13/hour vs $0.30/hour
```

**Free Tier**:
- Limited free training credits
- Estimated: $0-10/month for 2 models

---

## 📈 Cost Comparison

### Before Optimization (All Services)

| Service | Monthly Cost |
|---------|-------------|
| BigQuery | $10-30 |
| Vertex AI | $20-50 |
| Cloud Run | $5-15 |
| **Cloud Monitoring** | **$30-80** |
| **Cloud Logging** | **$30-80** |
| Cloud Storage | $2-5 |
| Other | $3-10 |
| **Total** | **$100-270** |

### After Optimization (Free Tier)

| Service | Monthly Cost |
|---------|-------------|
| BigQuery | **$0** (within free tier) |
| Vertex AI | **$0-10** (limited training) |
| Cloud Run | **$0** (within free tier) |
| ~~Cloud Monitoring~~ | **$0** (removed) |
| ~~Cloud Logging~~ | **$0** (removed) |
| Cloud Storage | **$0** (within free tier) |
| Other | **$0** |
| **Total** | **$0-10/month** |

**Savings**: **90-100%** ($100-260/month)

---

## 🚀 Deployment for Free Tier

### Step 1: Install Dependencies (Free Tier Optimized)

```powershell
pip install -r requirements.txt
```

**Removed packages**:
- ❌ `google-cloud-monitoring` (expensive)
- ❌ `google-cloud-logging` (expensive)

**Uses only**:
- ✅ Built-in Python `logging` module (FREE)
- ✅ `json` for metrics (FREE)
- ✅ `google-cloud-storage` (5GB free)

### Step 2: Configure Monitoring

```python
from monitoring import CostEffectiveMonitoring

# Initialize FREE monitoring
monitoring = CostEffectiveMonitoring(project_id="your-project")

# Track metrics (FREE)
monitoring.track_data_sync(
    source="supply_chain_api",
    records_synced=1000,
    duration_seconds=45.2
)

# Check health (FREE)
health = monitoring.check_system_health()

# Generate reports (FREE)
report = monitoring.generate_daily_report()

# Upload to Cloud Storage (5GB free)
monitoring.upload_metrics_to_storage()
```

### Step 3: Deploy to GCP

```powershell
# Optimized deployment (free tier)
.\deploy.ps1 -ProjectId YOUR_PROJECT_ID
```

**What's different**:
- ✅ Skips Cloud Monitoring API enablement
- ✅ Skips Cloud Logging API enablement
- ✅ Uses file-based monitoring instead
- ✅ Stays within free tier limits

---

## 📊 Free Tier Limits Summary

### Always Free (Forever)

| Resource | Monthly Limit | Our Usage | Status |
|----------|---------------|-----------|--------|
| BigQuery Storage | 10GB | 2GB | ✅ Safe |
| BigQuery Queries | 1TB | 100GB | ✅ Safe |
| Cloud Storage | 5GB | 2GB | ✅ Safe |
| Cloud Run Requests | 2M | 50K | ✅ Safe |
| Cloud Build | 120 min/day | 10 min | ✅ Safe |

### Trial Credits ($300 for 90 days)

| Resource | Estimated Cost | Notes |
|----------|----------------|-------|
| Vertex AI Training | $0-10/month | 2 models |
| Vertex AI Endpoints | $0 | Use batch predictions |
| Cloud Build (extra) | $0 | Within limits |

**Total Using Trial Credits**: $0-10/month  
**After Trial (optimized)**: $0-10/month (Vertex AI only)

---

## ⚠️ Cost Monitoring

### Set Up Budget Alerts

```bash
# Create budget alert (FREE to set up)
gcloud billing budgets create \
  --billing-account=YOUR_BILLING_ACCOUNT \
  --display-name="ESG Platform Budget" \
  --budget-amount=50 \
  --threshold-rules=50,90,100
```

### Monitor Usage

```python
# Check BigQuery usage (FREE)
monitoring.get_bigquery_metrics()

# Output:
# {
#   "total_queries": 150,
#   "total_gb_processed": 45.2,  # Well within 1TB limit
#   "avg_execution_time": 2.3
# }
```

### Daily Cost Check

```bash
# Check current month costs
gcloud billing accounts get-project-billing-info $PROJECT_ID
```

---

## 🎓 Tips for Staying Free

### 1. Optimize BigQuery Queries

```sql
-- Use clustering and partitioning
-- Avoid SELECT *
-- Use WHERE clauses to limit data
-- Use LIMIT for testing
```

### 2. Minimize Cloud Storage Operations

```python
# Upload in batches (daily vs per-record)
monitoring.upload_metrics_to_storage()  # Once per day

# Use lifecycle rules
bucket.add_lifecycle_delete_rule(age=30)  # Auto-cleanup
```

### 3. Optimize Cloud Run

```yaml
# Set minimum instances to 0 (scale to zero)
min-instances: 0

# Use smaller memory
memory: 512Mi  # vs 1Gi or 2Gi
```

### 4. Use Batch Processing

```python
# Batch predictions (cheaper than online)
predictions = model.batch_predict(input_data)  # vs online endpoint
```

---

## ✅ Free Tier Deployment Checklist

- [x] Remove Cloud Monitoring API dependency
- [x] Remove Cloud Logging API dependency
- [x] Implement file-based logging
- [x] Use Cloud Storage for metrics (5GB free)
- [x] Optimize BigQuery with partitioning
- [x] Set Cloud Run to scale to zero
- [x] Use batch predictions for ML
- [x] Set up budget alerts
- [x] Configure log rotation
- [x] Test within free tier limits

---

## 📞 Support

**Questions about costs?**
- Check: [GCP Pricing Calculator](https://cloud.google.com/products/calculator)
- Monitor: [GCP Console - Billing](https://console.cloud.google.com/billing)
- Alert: Set budget alerts at $10, $25, $50

**Free Tier Documentation**:
- [GCP Always Free](https://cloud.google.com/free)
- [BigQuery Free Tier](https://cloud.google.com/bigquery/pricing#free-tier)
- [Cloud Run Free Tier](https://cloud.google.com/run/pricing#free-tier)

---

## 🎯 Summary

**Before**: $100-270/month  
**After**: $0-10/month  
**Savings**: 90-100%

**Key Changes**:
1. ✅ File-based logging (not Cloud Logging API)
2. ✅ JSON metrics storage (not Cloud Monitoring API)
3. ✅ Cloud Storage backups (5GB free)
4. ✅ BigQuery native monitoring (FREE)
5. ✅ Optimized resource usage

**Result**: Production-grade platform within GCP Free Tier! 🎉

---

*Last Updated: October 21, 2025*
*Optimized for GCP Free Tier and Trial Accounts*
