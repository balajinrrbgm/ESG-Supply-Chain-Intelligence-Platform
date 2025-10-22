"""
Local ML Model Training for ESG Risk Assessment
Trains models locally without Vertex AI deployment to stay within free tier
"""

import os
import pandas as pd
import numpy as np
from typing import Dict
from datetime import datetime
import logging
import json

# Google Cloud imports
from google.cloud import bigquery

# ML imports
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report, r2_score
from sklearn.pipeline import Pipeline
import joblib

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ESGRiskMLTrainer:
    """
    ML Trainer for ESG Risk Assessment (Local Training)
    """

    def __init__(self, project_id: str):
        self.project_id = project_id
        self.bq_client = bigquery.Client(project=project_id)
        self.models_dir = "ml_models"
        os.makedirs(self.models_dir, exist_ok=True)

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

        logger.info("Extracting training data from BigQuery...")
        df = self.bq_client.query(query).to_dataframe()
        logger.info(f"Extracted {len(df)} records for training")

        return df

    def train_risk_classifier(self, df: pd.DataFrame) -> Dict:
        """Train ESG risk classification model"""

        logger.info("Training ESG Risk Classifier...")

        # Prepare features
        numeric_features = ['esg_score', 'carbon_footprint', 'overall_esg_score',
                          'environmental_score', 'social_score', 'governance_score',
                          'scope_1_emissions', 'scope_2_emissions', 'scope_3_emissions']

        for col in numeric_features:
            if col in df.columns:
                df[col] = df[col].fillna(df[col].median())

        # Encode categorical features
        le_country = LabelEncoder()
        le_industry = LabelEncoder()
        
        df['country_encoded'] = le_country.fit_transform(df['country'].fillna('Unknown'))
        df['industry_encoded'] = le_industry.fit_transform(df['industry_sector'].fillna('Unknown'))

        # Feature matrix
        feature_columns = [col for col in numeric_features if col in df.columns] + \
                         ['country_encoded', 'industry_encoded']
        X = df[feature_columns].values

        # Target variable
        le_risk = LabelEncoder()
        y = le_risk.fit_transform(df['risk_category'])

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
        model.fit(X_train, y_train)

        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        logger.info(f"Risk Classifier Accuracy: {accuracy:.3f}")
        logger.info(f"Classification Report:\n{classification_report(y_test, y_pred, target_names=le_risk.classes_)}")

        # Save model
        model_path = os.path.join(self.models_dir, "esg_risk_classifier.joblib")
        joblib.dump({
            'model': model,
            'feature_columns': feature_columns,
            'label_encoder': le_risk,
            'country_encoder': le_country,
            'industry_encoder': le_industry
        }, model_path)
        logger.info(f"Model saved to {model_path}")

        return {
            'accuracy': accuracy,
            'feature_count': len(feature_columns),
            'training_samples': len(X_train),
            'test_samples': len(X_test)
        }

    def train_compliance_predictor(self, df: pd.DataFrame) -> Dict:
        """Train compliance violation prediction model"""

        logger.info("Training Compliance Violation Predictor...")

        # Prepare features
        numeric_features = ['esg_score', 'carbon_footprint', 'overall_esg_score',
                          'environmental_score', 'social_score', 'governance_score']

        for col in numeric_features:
            if col in df.columns:
                df[col] = df[col].fillna(df[col].median())

        # Encode categorical
        le_country = LabelEncoder()
        df['country_encoded'] = le_country.fit_transform(df['country'].fillna('Unknown'))

        # Feature matrix
        feature_columns = [col for col in numeric_features if col in df.columns] + ['country_encoded']
        X = df[feature_columns].values
        y = df['compliance_violation'].values

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=8)
        model.fit(X_train, y_train)

        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        logger.info(f"Compliance Predictor Accuracy: {accuracy:.3f}")

        # Save model
        model_path = os.path.join(self.models_dir, "compliance_predictor.joblib")
        joblib.dump({
            'model': model,
            'feature_columns': feature_columns,
            'country_encoder': le_country
        }, model_path)
        logger.info(f"Model saved to {model_path}")

        return {
            'accuracy': accuracy,
            'feature_count': len(feature_columns),
            'training_samples': len(X_train),
            'test_samples': len(X_test)
        }

    def train_carbon_forecaster(self, df: pd.DataFrame) -> Dict:
        """Train carbon emissions forecasting model"""

        logger.info("Training Carbon Emissions Forecaster...")

        # Filter records with carbon data
        df_carbon = df[df['total_emissions'].notna()].copy()

        if len(df_carbon) < 50:
            logger.warning(f"Insufficient carbon data ({len(df_carbon)} records). Skipping carbon forecaster.")
            return {'status': 'skipped', 'reason': 'insufficient_data'}

        # Prepare features
        numeric_features = ['esg_score', 'overall_esg_score', 'environmental_score']

        for col in numeric_features:
            if col in df_carbon.columns:
                df_carbon[col] = df_carbon[col].fillna(df_carbon[col].median())

        # Feature matrix
        feature_columns = [col for col in numeric_features if col in df_carbon.columns]
        X = df_carbon[feature_columns].values
        y = df_carbon['total_emissions'].values

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train model
        model = GradientBoostingRegressor(n_estimators=100, random_state=42, max_depth=5)
        model.fit(X_train, y_train)

        # Evaluate
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        logger.info(f"Carbon Forecaster MSE: {mse:.2f}, R2: {r2:.3f}")

        # Save model
        model_path = os.path.join(self.models_dir, "carbon_forecaster.joblib")
        joblib.dump({
            'model': model,
            'feature_columns': feature_columns
        }, model_path)
        logger.info(f"Model saved to {model_path}")

        return {
            'mse': mse,
            'r2_score': r2,
            'feature_count': len(feature_columns),
            'training_samples': len(X_train),
            'test_samples': len(X_test)
        }

    def run_training_pipeline(self) -> Dict:
        """Run complete training pipeline"""

        logger.info("Starting ML Training Pipeline...")
        
        # Extract data
        df = self.extract_training_data()

        results = {
            'timestamp': datetime.now().isoformat(),
            'dataset_size': len(df),
            'models': {}
        }

        # Train all models
        try:
            results['models']['risk_classifier'] = self.train_risk_classifier(df)
        except Exception as e:
            logger.error(f"Risk classifier failed: {e}")
            results['models']['risk_classifier'] = {'status': 'failed', 'error': str(e)}

        try:
            results['models']['compliance_predictor'] = self.train_compliance_predictor(df)
        except Exception as e:
            logger.error(f"Compliance predictor failed: {e}")
            results['models']['compliance_predictor'] = {'status': 'failed', 'error': str(e)}

        try:
            results['models']['carbon_forecaster'] = self.train_carbon_forecaster(df)
        except Exception as e:
            logger.error(f"Carbon forecaster failed: {e}")
            results['models']['carbon_forecaster'] = {'status': 'failed', 'error': str(e)}

        # Save results
        results_path = os.path.join(self.models_dir, "training_results.json")
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)

        logger.info(f"Training results saved to {results_path}")
        return results


def main():
    """Main function"""

    project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "bnhack")

    trainer = ESGRiskMLTrainer(project_id)

    try:
        results = trainer.run_training_pipeline()
        print("\n" + "="*60)
        print(" ML TRAINING COMPLETE")
        print("="*60)
        print(f"\nDataset Size: {results['dataset_size']} records")
        print(f"\nModels Trained:")
        for model_name, metrics in results['models'].items():
            print(f"  - {model_name}:")
            for key, value in metrics.items():
                print(f"      {key}: {value}")
        print("\n" + "="*60)

    except Exception as e:
        logger.error(f"Training pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
