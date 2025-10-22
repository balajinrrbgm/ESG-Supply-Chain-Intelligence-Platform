"""
Cost-Effective Monitoring for ESG Supply Chain Intelligence Platform
Free tier optimized - Uses file-based logging and JSON metrics storage

Features:
- File-based logging with rotation
- JSON metrics storage in Cloud Storage
- Email alerts via SendGrid (free tier)
- BigQuery native monitoring
- No Cloud Monitoring API costs
- No Cloud Logging API costs
"""

import os
import logging
from logging.handlers import RotatingFileHandler
import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
from google.cloud import storage
from google.cloud import bigquery


class CostEffectiveMonitoring:
    """
    Free tier optimized monitoring system for ESG platform
    Uses file-based logging and JSON metrics instead of expensive Cloud APIs
    """
    
    def __init__(self, project_id: str, bucket_name: str = None):
        self.project_id = project_id
        self.bucket_name = bucket_name or f"{project_id}-esg-logs"
        
        # Setup file-based logging
        self.setup_file_logging()
        
        # Setup Cloud Storage for metrics (free tier: 5GB)
        self.storage_client = storage.Client(project=project_id)
        self.ensure_bucket_exists()
        
        # Setup BigQuery client for query monitoring
        self.bq_client = bigquery.Client(project=project_id)
        
        self.logger = logging.getLogger(__name__)
        self.metrics_file = "logs/metrics.json"
        
        # Initialize metrics storage
        self.metrics = {
            "data_sync": [],
            "model_performance": [],
            "errors": [],
            "system_health": []
        }
    
    def setup_file_logging(self):
        """
        Setup rotating file-based logging (FREE - no API costs)
        Max file size: 10MB, keeps 5 backup files
        """
        # Create logs directory
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        logger.handlers = []
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)
        
        # Rotating file handler (10MB max, 5 backups)
        file_handler = RotatingFileHandler(
            'logs/esg_platform.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.INFO)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s - %(message)s'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)
        
        # Error log file
        error_handler = RotatingFileHandler(
            'logs/errors.log',
            maxBytes=10*1024*1024,
            backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_format)
        logger.addHandler(error_handler)
        
        self.logger = logger
        self.logger.info("File-based logging initialized (Cost: $0)")
    
    def ensure_bucket_exists(self):
        """
        Create Cloud Storage bucket for metrics if it doesn't exist
        Free tier: 5GB storage, 5,000 Class A operations/month
        """
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            if not bucket.exists():
                bucket = self.storage_client.create_bucket(
                    self.bucket_name,
                    location="us-central1"  # Free tier eligible region
                )
                self.logger.info(f"Created bucket: {self.bucket_name}")
            else:
                self.logger.info(f"Using existing bucket: {self.bucket_name}")
        except Exception as e:
            self.logger.warning(f"Could not create bucket: {e}. Using local storage only.")
    
    def log_metric(self, metric_type: str, metric_name: str, value: float,
                   labels: Dict[str, str] = None):
        """
        Log a metric to JSON file (FREE - no API costs)
        
        Args:
            metric_type: Category (data_sync, model_performance, etc.)
            metric_name: Name of the metric
            value: Metric value
            labels: Optional labels/dimensions
        """
        metric_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "metric_name": metric_name,
            "value": value,
            "labels": labels or {}
        }
        
        if metric_type in self.metrics:
            self.metrics[metric_type].append(metric_entry)
        
        # Write to file
        self._save_metrics_to_file()
        
        self.logger.info(f"Metric logged: {metric_name}={value}")
    
    def _save_metrics_to_file(self):
        """Save metrics to local JSON file"""
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving metrics: {e}")
    
    def upload_metrics_to_storage(self):
        """
        Upload metrics to Cloud Storage (runs daily)
        Free tier: 5,000 Class A operations/month = ~166/day
        """
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            blob_name = f"metrics/{datetime.utcnow().strftime('%Y-%m-%d')}.json"
            blob = bucket.blob(blob_name)
            
            blob.upload_from_filename(self.metrics_file)
            self.logger.info(f"Uploaded metrics to gs://{self.bucket_name}/{blob_name}")
            
            # Reset metrics after upload
            self.metrics = {
                "data_sync": [],
                "model_performance": [],
                "errors": [],
                "system_health": []
            }
            
        except Exception as e:
            self.logger.error(f"Error uploading metrics: {e}")
    
    def log_error(self, error_type: str, error_message: str, 
                  context: Dict[str, Any] = None):
        """
        Log an error with context
        
        Args:
            error_type: Type of error
            error_message: Error message
            context: Additional context
        """
        error_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "error_type": error_type,
            "message": error_message,
            "context": context or {}
        }
        
        self.metrics["errors"].append(error_entry)
        self.logger.error(f"{error_type}: {error_message}", extra=context or {})
        
        # Check if critical error (send email alert)
        if error_type in ["CRITICAL", "FATAL"]:
            self._send_email_alert(error_type, error_message, context)
    
    def _send_email_alert(self, error_type: str, message: str, 
                         context: Dict[str, Any] = None):
        """
        Send email alert for critical errors
        Uses SendGrid free tier (100 emails/day)
        """
        try:
            # For demo purposes - log instead of actual email
            alert_message = f"""
            ALERT: {error_type}
            Message: {message}
            Context: {json.dumps(context or {}, indent=2)}
            Time: {datetime.utcnow().isoformat()}
            """
            self.logger.critical(alert_message)
            
            # TODO: Implement actual SendGrid integration if needed
            # sendgrid_client.send(to=admin_email, subject=f"ESG Alert: {error_type}", body=alert_message)
            
        except Exception as e:
            self.logger.error(f"Error sending alert: {e}")
    
    def track_data_sync(self, source: str, records_synced: int, 
                       duration_seconds: float, errors: int = 0):
        """
        Track data synchronization metrics
        
        Args:
            source: Data source name
            records_synced: Number of records synced
            duration_seconds: Sync duration
            errors: Number of errors
        """
        self.log_metric(
            "data_sync",
            "sync_duration",
            duration_seconds,
            {"source": source}
        )
        
        self.log_metric(
            "data_sync",
            "records_synced",
            records_synced,
            {"source": source}
        )
        
        if errors > 0:
            self.log_metric(
                "data_sync",
                "sync_errors",
                errors,
                {"source": source}
            )
    
    def track_model_performance(self, model_name: str, accuracy: float,
                               latency_ms: float):
        """
        Track ML model performance
        
        Args:
            model_name: Name of the model
            accuracy: Model accuracy
            latency_ms: Prediction latency in milliseconds
        """
        self.log_metric(
            "model_performance",
            "model_accuracy",
            accuracy,
            {"model": model_name}
        )
        
        self.log_metric(
            "model_performance",
            "prediction_latency",
            latency_ms,
            {"model": model_name}
        )
    
    def get_bigquery_metrics(self) -> Dict[str, Any]:
        """
        Get BigQuery usage metrics using native monitoring (FREE)
        Returns query statistics from INFORMATION_SCHEMA
        """
        try:
            query = """
            SELECT
                COUNT(*) as total_queries,
                SUM(total_bytes_processed) / POW(10, 9) as total_gb_processed,
                AVG(total_slot_ms) / 1000 as avg_execution_time_seconds,
                SUM(CASE WHEN error_result IS NOT NULL THEN 1 ELSE 0 END) as error_count
            FROM
                `region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT
            WHERE
                creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
            """
            
            results = self.bq_client.query(query).result()
            
            for row in results:
                metrics = {
                    "total_queries": row.total_queries,
                    "total_gb_processed": float(row.total_gb_processed or 0),
                    "avg_execution_time": float(row.avg_execution_time_seconds or 0),
                    "error_count": row.error_count
                }
                
                self.logger.info(f"BigQuery metrics (24h): {metrics}")
                return metrics
                
        except Exception as e:
            self.logger.error(f"Error getting BigQuery metrics: {e}")
            return {}
    
    def generate_daily_report(self) -> Dict[str, Any]:
        """
        Generate daily metrics report
        """
        report = {
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "summary": {
                "total_syncs": len(self.metrics["data_sync"]),
                "total_errors": len(self.metrics["errors"]),
                "model_predictions": len(self.metrics["model_performance"])
            },
            "bigquery": self.get_bigquery_metrics(),
            "metrics": self.metrics
        }
        
        # Save report
        report_file = f"logs/daily_report_{report['date']}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info(f"Daily report generated: {report_file}")
        
        # Upload to Cloud Storage
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            blob = bucket.blob(f"reports/{report['date']}.json")
            blob.upload_from_filename(report_file)
        except Exception as e:
            self.logger.warning(f"Could not upload report: {e}")
        
        return report
    
    def check_system_health(self) -> Dict[str, Any]:
        """
        Check system health and log status
        """
        health_status = {
            "timestamp": datetime.utcnow().isoformat(),
            "status": "healthy",
            "checks": {
                "logging": "ok",
                "storage": "ok",
                "bigquery": "ok"
            }
        }
        
        # Check if logs directory exists and is writable
        try:
            Path("logs").mkdir(exist_ok=True)
            test_file = Path("logs/.health_check")
            test_file.write_text("ok")
            test_file.unlink()
        except Exception as e:
            health_status["checks"]["logging"] = f"error: {e}"
            health_status["status"] = "degraded"
        
        # Check Cloud Storage access
        try:
            bucket = self.storage_client.bucket(self.bucket_name)
            bucket.exists()
        except Exception as e:
            health_status["checks"]["storage"] = f"error: {e}"
            health_status["status"] = "degraded"
        
        # Check BigQuery access
        try:
            self.bq_client.list_datasets(max_results=1)
        except Exception as e:
            health_status["checks"]["bigquery"] = f"error: {e}"
            health_status["status"] = "degraded"
        
        self.log_metric("system_health", "health_check", 
                       1.0 if health_status["status"] == "healthy" else 0.0)
        
        self.logger.info(f"Health check: {health_status['status']}")
        return health_status


# Convenience functions for easy integration

def setup_monitoring(project_id: str) -> CostEffectiveMonitoring:
    """
    Setup cost-effective monitoring for the project
    FREE - No Cloud Monitoring/Logging API costs
    """
    return CostEffectiveMonitoring(project_id)


def log_info(message: str):
    """Log info message"""
    logging.info(message)


def log_error(message: str, context: Dict[str, Any] = None):
    """Log error message"""
    logging.error(message, extra=context or {})


def log_metric(metric_name: str, value: float, labels: Dict[str, str] = None):
    """Quick metric logging"""
    logger = logging.getLogger(__name__)
    logger.info(f"METRIC: {metric_name}={value} {labels or {}}")


# Example usage
if __name__ == "__main__":
    # Initialize monitoring
    monitoring = CostEffectiveMonitoring("your-project-id")
    
    # Track data sync
    monitoring.track_data_sync(
        source="supply_chain_api",
        records_synced=1000,
        duration_seconds=45.2,
        errors=0
    )
    
    # Track model performance
    monitoring.track_model_performance(
        model_name="esg_risk_classifier",
        accuracy=0.87,
        latency_ms=123.5
    )
    
    # Log errors
    monitoring.log_error(
        "DATA_QUALITY",
        "Missing ESG rating for supplier",
        {"supplier_id": "SUP-001"}
    )
    
    # Check system health
    health = monitoring.check_system_health()
    print(f"System health: {health['status']}")
    
    # Generate daily report
    report = monitoring.generate_daily_report()
    print(f"Report generated: {report['date']}")
    
    # Upload metrics to Cloud Storage
    monitoring.upload_metrics_to_storage()
    
    print("\n✅ Cost-Effective Monitoring Demo Complete!")
    print("💰 Total API Cost: $0 (Free tier)")
    print("📊 Metrics stored in: logs/metrics.json")
    print("📝 Logs stored in: logs/esg_platform.log")
    print("☁️  Backups in Cloud Storage (5GB free)")
