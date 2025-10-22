"""
Vertex AI ML Pipeline for ESG Risk Assessment and Compliance Monitoring
Uses Google Cloud Vertex AI to build and deploy ML models for ESG analysis
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
import logging

# Google Cloud imports
from google.cloud import aiplatform
from google.cloud import bigquery
from google.cloud.aiplatform import gapic as aip
from google.cloud.aiplatform_v1.types import model_service

# ML imports
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
from sklearn.pipeline import Pipeline
import joblib

class ESGRiskMLPipeline:
    """
    ML Pipeline for ESG Risk Assessment using Vertex AI
    """

    def __init__(self, project_id: str, location: str = "us-central1"):
        self.project_id = project_id
        self.location = location
        self.bq_client = bigquery.Client(project=project_id)

        # Initialize Vertex AI
        aiplatform.init(project=project_id, location=location)

        self.logger = logging.getLogger(__name__)

    def extract_training_data(self) -> pd.DataFrame:
        """Extract training data from BigQuery for ESG risk modeling"""

        query = f"""
        WITH esg_features AS (
          SELECT 
            sc.supplier_id,
            sc.supplier_name,
            sc.country,
            sc.industry_sector,
            sc.esg_score,
            sc.carbon_footprint,
            sc.risk_level,
            sc.compliance_status,

            -- ESG ratings features
            er.overall_esg_score,
            er.environmental_score,
            er.social_score,
            er.governance_score,

            -- Carbon emissions features
            ce.scope_1_emissions,
            ce.scope_2_emissions,
            ce.scope_3_emissions,
            ce.total_emissions,
            ce.verification_status,

            -- Create target variable for risk classification
            CASE 
              WHEN sc.esg_score < 30 THEN 'HIGH_RISK'
              WHEN sc.esg_score < 60 THEN 'MEDIUM_RISK'
              ELSE 'LOW_RISK'
            END as risk_category,

            -- Compliance violation prediction target
            CASE 
              WHEN sc.compliance_status = 'NON_COMPLIANT' THEN 1
              ELSE 0
            END as compliance_violation

          FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data` sc
          LEFT JOIN `{self.project_id}.esg_supply_chain_data.esg_ratings` er
            ON sc.supplier_name = er.company_name
          LEFT JOIN `{self.project_id}.esg_supply_chain_data.carbon_emissions` ce
            ON sc.supplier_id = ce.company_id
          WHERE 
            DATE(sc.extracted_at) >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 YEAR)
            AND sc.esg_score IS NOT NULL
            AND er.overall_esg_score IS NOT NULL
        )
        SELECT * FROM esg_features
        """

        df = self.bq_client.query(query).to_dataframe()
        self.logger.info(f"Extracted {len(df)} records for training")

        return df

    def preprocess_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Preprocess data for ML training"""

        # Handle missing values
        numeric_columns = ['esg_score', 'carbon_footprint', 'overall_esg_score',
                          'environmental_score', 'social_score', 'governance_score',
                          'scope_1_emissions', 'scope_2_emissions', 'scope_3_emissions']

        for col in numeric_columns:
            if col in df.columns:
                df[col] = df[col].fillna(df[col].median())

        # Encode categorical variables
        le_country = LabelEncoder()
        le_industry = LabelEncoder()
        le_verification = LabelEncoder()

        df['country_encoded'] = le_country.fit_transform(df['country'].fillna('Unknown'))
        df['industry_encoded'] = le_industry.fit_transform(df['industry_sector'].fillna('Unknown'))
        df['verification_encoded'] = le_verification.fit_transform(df['verification_status'].fillna('Not Verified'))

        # Create feature matrix
        feature_columns = [
            'esg_score', 'carbon_footprint', 'overall_esg_score',
            'environmental_score', 'social_score', 'governance_score',
            'scope_1_emissions', 'scope_2_emissions', 'scope_3_emissions',
            'country_encoded', 'industry_encoded', 'verification_encoded'
        ]

        # Filter only available columns
        available_features = [col for col in feature_columns if col in df.columns]
        X = df[available_features].values

        # Target variable for risk classification
        le_risk = LabelEncoder()
        y = le_risk.fit_transform(df['risk_category'])

        # Save encoders for later use
        self.encoders = {
            'country': le_country,
            'industry': le_industry,
            'verification': le_verification,
            'risk': le_risk
        }

        return X, y, available_features

    def train_esg_risk_model(self, X: np.ndarray, y: np.ndarray, features: List[str]) -> Pipeline:
        """Train ESG risk classification model"""

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Create pipeline
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                class_weight='balanced'
            ))
        ])

        # Train model
        pipeline.fit(X_train, y_train)

        # Evaluate model
        y_pred = pipeline.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        self.logger.info(f"ESG Risk Model Accuracy: {accuracy:.3f}")
        self.logger.info("Classification Report:")
        self.logger.info(classification_report(y_test, y_pred))

        return pipeline

    def train_compliance_violation_model(self, df: pd.DataFrame) -> Pipeline:
        """Train compliance violation prediction model"""

        # Prepare features for compliance prediction
        feature_columns = [
            'esg_score', 'carbon_footprint', 'overall_esg_score',
            'environmental_score', 'social_score', 'governance_score',
            'country_encoded', 'industry_encoded'
        ]

        available_features = [col for col in feature_columns if col in df.columns]
        X = df[available_features].values
        y = df['compliance_violation'].values

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Create pipeline
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=6,
                random_state=42
            ))
        ])

        # Train model
        pipeline.fit(X_train, y_train)

        # Evaluate model
        y_pred = pipeline.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)

        self.logger.info(f"Compliance Model MSE: {mse:.3f}")

        return pipeline

    def deploy_model_to_vertex_ai(self, model_pipeline: Pipeline, model_name: str) -> str:
        """Deploy trained model to Vertex AI Model Registry"""

        # Save model locally (use temp directory that works on all platforms)
        import tempfile
        temp_dir = tempfile.gettempdir()
        model_path = os.path.join(temp_dir, f"{model_name}.joblib")
        joblib.dump(model_pipeline, model_path)

        # Create model artifact
        model = aiplatform.Model.upload(
            display_name=model_name,
            artifact_uri=model_path,
            serving_container_image_uri="gcr.io/cloud-aiplatform/prediction/sklearn-cpu.0-24:latest",
            description=f"ESG Risk Assessment Model - {model_name}"
        )

        # Deploy to endpoint
        endpoint = model.deploy(
            deployed_model_display_name=f"{model_name}-endpoint",
            machine_type="n1-standard-2",
            min_replica_count=1,
            max_replica_count=3,
            traffic_percentage=100
        )

        self.logger.info(f"Model deployed to endpoint: {endpoint.resource_name}")
        return endpoint.resource_name

    def create_feature_store(self) -> None:
        """Create Vertex AI Feature Store for ESG features"""

        # Create feature store
        feature_store = aiplatform.Featurestore.create(
            featurestore_id="esg-feature-store",
            location=self.location,
            online_serving_config={"fixed_node_count": 1}
        )

        # Create entity type for suppliers
        supplier_entity = feature_store.create_entity_type(
            entity_type_id="suppliers",
            description="Supply chain entities for ESG tracking"
        )

        # Define features
        esg_features = [
            {"feature_id": "esg_score", "value_type": "DOUBLE"},
            {"feature_id": "carbon_footprint", "value_type": "DOUBLE"},
            {"feature_id": "environmental_score", "value_type": "DOUBLE"},
            {"feature_id": "social_score", "value_type": "DOUBLE"},
            {"feature_id": "governance_score", "value_type": "DOUBLE"},
            {"feature_id": "risk_level", "value_type": "STRING"},
            {"feature_id": "compliance_status", "value_type": "STRING"}
        ]

        # Create features
        for feature_config in esg_features:
            supplier_entity.create_feature(
                feature_id=feature_config["feature_id"],
                value_type=feature_config["value_type"],
                description=f"ESG feature: {feature_config['feature_id']}"
            )

        self.logger.info("Feature store created successfully")

    def run_training_pipeline(self) -> Dict[str, str]:
        """Run the complete ML training pipeline"""

        # Extract data
        df = self.extract_training_data()

        # Preprocess data
        X, y, features = self.preprocess_data(df)

        # Train ESG risk model
        risk_model = self.train_esg_risk_model(X, y, features)

        # Train compliance model
        compliance_model = self.train_compliance_violation_model(df)

        # Deploy models to Vertex AI
        risk_endpoint = self.deploy_model_to_vertex_ai(risk_model, "esg-risk-classifier")
        compliance_endpoint = self.deploy_model_to_vertex_ai(compliance_model, "compliance-predictor")

        # Create feature store
        self.create_feature_store()

        return {
            "risk_model_endpoint": risk_endpoint,
            "compliance_model_endpoint": compliance_endpoint,
            "training_completed": datetime.now().isoformat(),
            "training_samples": len(df)
        }

def main():
    """Main function to run the ML pipeline"""

    # Configuration
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "bnhack")
    location = os.getenv("VERTEX_AI_MODEL_LOCATION", "us-central1")

    # Initialize and run pipeline
    pipeline = ESGRiskMLPipeline(project_id, location)

    try:
        results = pipeline.run_training_pipeline()
        print("✅ ML Pipeline completed successfully!")
        print(f"Results: {results}")

    except Exception as e:
        logging.error(f"Pipeline failed: {e}")
        raise

if __name__ == "__main__":
    main()
