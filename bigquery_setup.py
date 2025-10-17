"""
BigQuery Setup Script for ESG Supply Chain Intelligence Platform
Creates necessary datasets, tables, and views for the ESG data pipeline
"""

import os
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import logging

class BigQuerySetup:
    """
    Setup BigQuery infrastructure for ESG Supply Chain Intelligence
    """

    def __init__(self, project_id: str, dataset_name: str = "esg_supply_chain_data"):
        self.project_id = project_id
        self.dataset_name = dataset_name
        self.client = bigquery.Client(project=project_id)
        self.logger = logging.getLogger(__name__)

    def create_dataset(self):
        """Create the main dataset"""

        dataset_id = f"{self.project_id}.{self.dataset_name}"
        dataset = bigquery.Dataset(dataset_id)

        # Set dataset properties
        dataset.location = "US"
        dataset.description = "ESG Supply Chain Intelligence Platform - Main Dataset"

        try:
            dataset = self.client.create_dataset(dataset, timeout=30)
            self.logger.info(f"Created dataset {dataset.dataset_id}")
        except Exception as e:
            if "already exists" in str(e):
                self.logger.info(f"Dataset {dataset_id} already exists")
            else:
                self.logger.error(f"Error creating dataset: {e}")
                raise

    def create_supply_chain_table(self):
        """Create supply chain data table"""

        table_id = f"{self.project_id}.{self.dataset_name}.supply_chain_data"

        schema = [
            bigquery.SchemaField("record_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("supplier_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("supplier_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("country", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("industry_sector", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("esg_score", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("carbon_footprint", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("certifications", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("risk_level", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("compliance_status", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("last_audit_date", "DATE", mode="NULLABLE"),
            bigquery.SchemaField("extracted_at", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("data_source", "STRING", mode="NULLABLE"),
        ]

        table = bigquery.Table(table_id, schema=schema)
        table.description = "Supply chain transparency and ESG data"

        # Set up partitioning by date
        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="extracted_at"
        )

        # Set up clustering
        table.clustering_fields = ["country", "industry_sector", "risk_level"]

        try:
            table = self.client.create_table(table, timeout=30)
            self.logger.info(f"Created table {table.table_id}")
        except Exception as e:
            if "already exists" in str(e):
                self.logger.info(f"Table {table_id} already exists")
            else:
                self.logger.error(f"Error creating supply_chain_data table: {e}")
                raise

    def create_esg_ratings_table(self):
        """Create ESG ratings table"""

        table_id = f"{self.project_id}.{self.dataset_name}.esg_ratings"

        schema = [
            bigquery.SchemaField("company_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("company_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("ticker", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("overall_esg_score", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("environmental_score", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("social_score", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("governance_score", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("rating_agency", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("rating_date", "DATE", mode="NULLABLE"),
            bigquery.SchemaField("industry", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("market_cap", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("extracted_at", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("data_source", "STRING", mode="NULLABLE"),
        ]

        table = bigquery.Table(table_id, schema=schema)
        table.description = "ESG ratings data from various rating agencies"

        # Set up partitioning
        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="extracted_at"
        )

        table.clustering_fields = ["industry", "rating_agency"]

        try:
            table = self.client.create_table(table, timeout=30)
            self.logger.info(f"Created table {table.table_id}")
        except Exception as e:
            if "already exists" in str(e):
                self.logger.info(f"Table {table_id} already exists")
            else:
                self.logger.error(f"Error creating esg_ratings table: {e}")
                raise

    def create_carbon_emissions_table(self):
        """Create carbon emissions table"""

        table_id = f"{self.project_id}.{self.dataset_name}.carbon_emissions"

        schema = [
            bigquery.SchemaField("company_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("facility_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("reporting_period", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("scope_1_emissions", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("scope_2_emissions", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("scope_3_emissions", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("total_emissions", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("verification_status", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("methodology", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("country", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("facility_type", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("extracted_at", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("data_source", "STRING", mode="NULLABLE"),
        ]

        table = bigquery.Table(table_id, schema=schema)
        table.description = "Carbon emissions data by scope and facility"

        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="extracted_at"
        )

        table.clustering_fields = ["country", "facility_type", "verification_status"]

        try:
            table = self.client.create_table(table, timeout=30)
            self.logger.info(f"Created table {table.table_id}")
        except Exception as e:
            if "already exists" in str(e):
                self.logger.info(f"Table {table_id} already exists")
            else:
                self.logger.error(f"Error creating carbon_emissions table: {e}")
                raise

    def create_compliance_alerts_table(self):
        """Create compliance alerts table"""

        table_id = f"{self.project_id}.{self.dataset_name}.compliance_alerts"

        schema = [
            bigquery.SchemaField("alert_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("supplier_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("supplier_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("alert_type", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("alert_severity", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("alert_description", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("trigger_value", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("threshold_value", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("status", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("created_at", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("resolved_at", "TIMESTAMP", mode="NULLABLE"),
            bigquery.SchemaField("assigned_to", "STRING", mode="NULLABLE"),
        ]

        table = bigquery.Table(table_id, schema=schema)
        table.description = "Compliance alerts and violations tracking"

        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="created_at"
        )

        table.clustering_fields = ["alert_type", "alert_severity", "status"]

        try:
            table = self.client.create_table(table, timeout=30)
            self.logger.info(f"Created table {table.table_id}")
        except Exception as e:
            if "already exists" in str(e):
                self.logger.info(f"Table {table_id} already exists")
            else:
                self.logger.error(f"Error creating compliance_alerts table: {e}")
                raise

    def create_views(self):
        """Create useful views for analytics"""

        # ESG Summary View
        esg_summary_view = f"""
        CREATE OR REPLACE VIEW `{self.project_id}.{self.dataset_name}.esg_summary_view` AS
        SELECT 
          sc.supplier_name,
          sc.supplier_id,
          sc.country,
          sc.industry_sector,
          sc.esg_score as supply_chain_esg_score,
          er.overall_esg_score as rating_agency_esg_score,
          er.environmental_score,
          er.social_score,
          er.governance_score,
          ce.total_emissions,
          sc.compliance_status,
          sc.risk_level,
          CASE 
            WHEN sc.esg_score < 30 OR er.overall_esg_score < 30 THEN 'High Risk'
            WHEN sc.esg_score < 60 OR er.overall_esg_score < 60 THEN 'Medium Risk'
            ELSE 'Low Risk'
          END as calculated_risk_level,
          DATE(sc.extracted_at) as data_date
        FROM `{self.project_id}.{self.dataset_name}.supply_chain_data` sc
        LEFT JOIN `{self.project_id}.{self.dataset_name}.esg_ratings` er
          ON sc.supplier_name = er.company_name
        LEFT JOIN `{self.project_id}.{self.dataset_name}.carbon_emissions` ce
          ON sc.supplier_id = ce.company_id
        WHERE DATE(sc.extracted_at) = CURRENT_DATE()
        """

        # Industry Benchmark View
        industry_benchmark_view = f"""
        CREATE OR REPLACE VIEW `{self.project_id}.{self.dataset_name}.industry_benchmark_view` AS
        SELECT 
          industry_sector,
          COUNT(*) as supplier_count,
          AVG(esg_score) as avg_esg_score,
          PERCENTILE_CONT(esg_score, 0.5) OVER(PARTITION BY industry_sector) as median_esg_score,
          AVG(carbon_footprint) as avg_carbon_footprint,
          COUNT(CASE WHEN compliance_status = 'NON_COMPLIANT' THEN 1 END) as non_compliant_count,
          ROUND(COUNT(CASE WHEN compliance_status = 'NON_COMPLIANT' THEN 1 END) / COUNT(*) * 100, 2) as non_compliance_rate
        FROM `{self.project_id}.{self.dataset_name}.supply_chain_data`
        WHERE DATE(extracted_at) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
          AND industry_sector IS NOT NULL
        GROUP BY industry_sector
        HAVING supplier_count >= 5
        ORDER BY avg_esg_score DESC
        """

        views = [
            ("esg_summary_view", esg_summary_view),
            ("industry_benchmark_view", industry_benchmark_view)
        ]

        for view_name, view_sql in views:
            try:
                job = self.client.query(view_sql)
                job.result()  # Wait for completion
                self.logger.info(f"Created view {view_name}")
            except Exception as e:
                self.logger.error(f"Error creating view {view_name}: {e}")
                raise

    def setup_all(self):
        """Setup complete BigQuery infrastructure"""

        self.logger.info("Starting BigQuery setup for ESG Supply Chain Intelligence Platform")

        # Create dataset
        self.create_dataset()

        # Create tables
        self.create_supply_chain_table()
        self.create_esg_ratings_table()
        self.create_carbon_emissions_table()
        self.create_compliance_alerts_table()

        # Create views
        self.create_views()

        self.logger.info("BigQuery setup completed successfully")

def main():
    """Main function to setup BigQuery infrastructure"""

    project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
    if not project_id:
        raise ValueError("GOOGLE_CLOUD_PROJECT_ID environment variable must be set")

    setup = BigQuerySetup(project_id)
    setup.setup_all()

    print("✅ BigQuery setup completed successfully!")
    print(f"📊 Dataset: {project_id}.esg_supply_chain_data")
    print("🏗️ Created tables: supply_chain_data, esg_ratings, carbon_emissions, compliance_alerts")
    print("👁️ Created views: esg_summary_view, industry_benchmark_view")

if __name__ == "__main__":
    main()
