# 🎯 Project Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        ESG DATA SOURCES                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐│
│  │ Supply Chain │  │ ESG Ratings  │  │    Carbon    │  │  Compliance ││
│  │     APIs     │  │  Providers   │  │   Tracking   │  │   Systems   ││
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬──────┘│
└─────────┼──────────────────┼──────────────────┼──────────────────┼──────┘
          │                  │                  │                  │
          └──────────────────┴──────────────────┴──────────────────┘
                                     │
                                     ▼
          ┌─────────────────────────────────────────────────────────┐
          │          FIVETRAN CONNECTOR SDK (Python)                │
          │  ┌───────────────────────────────────────────────────┐  │
          │  │  • Custom Python Connector                        │  │
          │  │  • Rate Limiting & Circuit Breaker                │  │
          │  │  • Retry Logic with Exponential Backoff           │  │
          │  │  • State Management for Incremental Syncs         │  │
          │  │  • Data Validation & Quality Checks               │  │
          │  │  • Structured Logging & Error Tracking            │  │
          │  └───────────────────────────────────────────────────┘  │
          └──────────────────────┬──────────────────────────────────┘
                                 │ Auto-scaling
                                 │ Managed by Fivetran
                                 ▼
          ┌─────────────────────────────────────────────────────────┐
          │              GOOGLE CLOUD BIGQUERY                       │
          │  ┌───────────────────────────────────────────────────┐  │
          │  │  Dataset: esg_supply_chain_data                   │  │
          │  │                                                    │  │
          │  │  Tables:                                           │  │
          │  │    • supply_chain_data (partitioned, clustered)   │  │
          │  │    • esg_ratings (partitioned, clustered)         │  │
          │  │    • carbon_emissions (partitioned, clustered)    │  │
          │  │    • compliance_alerts                            │  │
          │  │                                                    │  │
          │  │  Views:                                            │  │
          │  │    • esg_summary_view                             │  │
          │  │    • industry_benchmark_view                      │  │
          │  └───────────────────────────────────────────────────┘  │
          └──────┬───────────────────────────┬──────────────────────┘
                 │                           │
                 ▼                           ▼
    ┌────────────────────────┐   ┌─────────────────────────────┐
    │   VERTEX AI ML         │   │   VERTEX AI LLM/RAG         │
    │   ┌────────────────┐   │   │   ┌─────────────────────┐   │
    │   │ Risk           │   │   │   │ Gemini Pro for      │   │
    │   │ Classification │   │   │   │ Document Analysis   │   │
    │   │ Model          │   │   │   │                     │   │
    │   │                │   │   │   │ PaLM for Text       │   │
    │   │ Compliance     │   │   │   │ Generation          │   │
    │   │ Violation      │   │   │   │                     │   │
    │   │ Predictor      │   │   │   │ RAG System for      │   │
    │   │                │   │   │   │ Policy Compliance   │   │
    │   │ Feature Store  │   │   │   │                     │   │
    │   │                │   │   │   │ Agentic Workflow    │   │
    │   │ AutoML         │   │   │   │ for Supplier        │   │
    │   │ Capabilities   │   │   │   │ Assessment          │   │
    │   └────────────────┘   │   │   └─────────────────────┘   │
    └────────────┬───────────┘   └──────────────┬──────────────┘
                 │                              │
                 └──────────────┬───────────────┘
                                │
                                ▼
              ┌─────────────────────────────────────────┐
              │     REAL-TIME DASHBOARD (Cloud Run)     │
              │  ┌───────────────────────────────────┐  │
              │  │  • Interactive ESG Metrics        │  │
              │  │  • Risk Distribution Charts       │  │
              │  │  • Compliance Alerts              │  │
              │  │  • Carbon Footprint Trends        │  │
              │  │  • Industry Benchmarking          │  │
              │  │  • Supplier Risk Heatmap          │  │
              │  │  • Real-time Notifications        │  │
              │  └───────────────────────────────────┘  │
              └─────────────────┬───────────────────────┘
                                │
                                ▼
              ┌─────────────────────────────────────────┐
              │    COST-EFFECTIVE MONITORING (FREE!)    │
              │  ┌───────────────────────────────────┐  │
              │  │  • File-based Logging ($0)        │  │
              │  │  • JSON Metrics Storage ($0)      │  │
              │  │  • Cloud Storage Backups (5GB)    │  │
              │  │  • BigQuery Native Monitoring     │  │
              │  │  • Error Tracking                 │  │
              │  │  • Email Alerts via Logs          │  │
              │  └───────────────────────────────────┘  │
              └─────────────────────────────────────────┘
```

## Data Flow

### 1. Data Ingestion Flow
```
ESG APIs → Fivetran Connector (with validation) → BigQuery Tables
                     │
                     ├→ Rate Limiting
                     ├→ Retry Logic
                     ├→ Circuit Breaker
                     ├→ Data Transformation
                     └→ State Management
```

### 2. ML Pipeline Flow
```
BigQuery → Feature Engineering → Model Training → Model Deployment → Predictions
    │              │                    │                │
    └─→ Data     └─→ Feature        └─→ Vertex AI    └─→ Endpoints
        Extraction    Store               Models
```

### 3. LLM/RAG Flow
```
User Query → Embedding → Vector Search → Context Retrieval → LLM → Answer
                │              │                  │             │
            Text         Matching            Policy         Gemini/
            Embedding     Engine             Documents      PaLM
```

### 4. Agentic Workflow
```
Supplier ID → Data Gathering → ESG Analysis → Compliance Check → 
              │                     │              │
              └→ Carbon Analysis → Risk Scoring → Recommendations
```

## Component Details

### Fivetran Connector SDK
- **Language**: Python 3.9+
- **Features**:
  - Custom data source integration
  - Incremental sync with state management
  - Production-grade error handling
  - Rate limiting (100 calls/minute)
  - Circuit breaker pattern
  - Automatic retries with exponential backoff
  - Data validation and quality checks

### BigQuery Infrastructure
- **Dataset**: `esg_supply_chain_data`
- **Partitioning**: By `extracted_at` (daily)
- **Clustering**: By `country`, `industry_sector`, `risk_level`
- **Storage**: Optimized for analytical queries
- **Cost**: ~$50-200/month (depending on volume)

### Vertex AI ML Models
1. **ESG Risk Classification**
   - Algorithm: Random Forest
   - Accuracy: >85%
   - Features: ESG scores, carbon data, industry, country
   - Output: LOW_RISK, MEDIUM_RISK, HIGH_RISK

2. **Compliance Violation Predictor**
   - Algorithm: Gradient Boosting
   - Purpose: Proactive compliance monitoring
   - Features: Historical compliance, ESG metrics
   - Output: Violation probability score

### LLM/RAG System
- **Models**: Gemini Pro, PaLM 2
- **Vector Database**: Vertex AI Matching Engine
- **Use Cases**:
  - ESG document analysis
  - Policy compliance Q&A
  - Automated report generation
  - Supplier assessment

### Dashboard (Cloud Run)
- **Framework**: Flask + Plotly
- **Hosting**: Cloud Run (serverless)
- **Auto-scaling**: 0-10 instances
- **Features**:
  - Real-time metrics
  - Interactive visualizations
  - Compliance alerts
  - Export capabilities

### Monitoring Stack (Cost-Optimized for Free Tier)
- **Logging**: File-based rotating logs (10MB max, 5 backups) - **$0 cost**
- **Metrics**: JSON files stored locally + Cloud Storage backups - **$0 cost**
- **Alerts**: Email alerts via logs for critical errors - **$0 cost**
- **Dashboard**: Daily reports in JSON format - **$0 cost**
- **BigQuery Monitoring**: Native INFORMATION_SCHEMA queries - **$0 cost**
- **Retention**: 30 days in Cloud Storage (5GB free tier)

**COST SAVINGS**: Replaced Cloud Monitoring API ($30-80/month) and Cloud Logging API ($30-80/month) with FREE alternatives!

See [COST_OPTIMIZATION.md](../COST_OPTIMIZATION.md) for implementation details.

## Security Architecture

```
┌─────────────────────────────────────────────┐
│         Security Layers                      │
│                                              │
│  1. IAM & Authentication                     │
│     • Service Accounts                       │
│     • Role-based Access Control              │
│     • API Key Management                     │
│                                              │
│  2. Data Protection                          │
│     • Encryption at Rest (GCP managed)       │
│     • Encryption in Transit (TLS 1.2+)       │
│     • Secret Manager for API keys            │
│                                              │
│  3. Network Security                         │
│     • VPC Service Controls (optional)        │
│     • Cloud Armor (optional)                 │
│     • Private Service Connect                │
│                                              │
│  4. Compliance                               │
│     • Audit Logging                          │
│     • Data Retention Policies                │
│     • GDPR Compliance Features               │
│                                              │
│  5. Monitoring                               │
│     • Anomaly Detection                      │
│     • Security Event Logging                 │
│     • Threat Detection (Security Command)    │
└─────────────────────────────────────────────┘
```

## Scalability

### Current Capacity
- **Suppliers**: Up to 50,000
- **Data Points**: Millions of records
- **API Calls**: 100/minute (rate limited)
- **Dashboard Users**: Concurrent 100+
- **Query Performance**: <2s for most queries

### Scaling Strategies
1. **Horizontal Scaling**: Cloud Run auto-scales to demand
2. **Vertical Scaling**: Increase machine types for ML training
3. **Data Partitioning**: BigQuery handles petabyte scale
4. **Caching**: Redis/Memorystore for frequent queries
5. **CDN**: Cloud CDN for static assets

## Cost Optimization (FREE TIER OPTIMIZED!)

### Current Monthly Costs (Free Tier - RECOMMENDED)
- BigQuery: **$0** (within 10GB + 1TB query free tier)
- Vertex AI: **$0-10** (limited training, batch predictions)
- Cloud Run: **$0** (within 2M requests/month free tier)
- ~~Monitoring~~: **$0** (REMOVED - using file-based logging)
- ~~Cloud Logging~~: **$0** (REMOVED - using local log files)
- Storage: **$0** (within 5GB free tier)
- **Total**: **$0-10/month** 🎉

**SAVINGS**: 90-100% cost reduction! Perfect for trial accounts.

### Full Production Costs (Optional - After Free Trial)
If you scale beyond free tier:
- BigQuery: $50-200 (large data volumes)
- Vertex AI: $100-300 (online endpoints, AutoML)
- Cloud Run: $10-30 (high traffic)
- Storage: $5-10 (large backups)
- **Total**: ~$125-540/month

### Free Tier Optimization Strategies
1. ✅ **File-based logging** instead of Cloud Logging API ($0 cost)
2. ✅ **JSON metrics storage** instead of Cloud Monitoring API ($0 cost)
3. ✅ **BigQuery partitioning/clustering** to stay within 1TB query limit
4. ✅ **Cloud Run scale to zero** (min instances = 0)
5. ✅ **Batch predictions** instead of online endpoints (cheaper)
6. ✅ **Cloud Storage lifecycle rules** (auto-delete old logs after 30 days)
7. ✅ **Regional storage** (us-central1) instead of multi-regional

See [COST_OPTIMIZATION.md](../COST_OPTIMIZATION.md) for detailed implementation.

## High Availability

- **BigQuery**: 99.99% SLA (Google-managed)
- **Cloud Run**: Multi-zone deployment
- **Vertex AI**: Managed service with auto-recovery
- **Fivetran**: Built-in redundancy and retries
- **Overall Target**: 99.9% uptime

## Disaster Recovery

- **Backup**: BigQuery snapshots (automated)
- **Recovery Time**: <1 hour
- **Recovery Point**: <1 hour (incremental syncs)
- **Cross-region**: Optional for critical data
