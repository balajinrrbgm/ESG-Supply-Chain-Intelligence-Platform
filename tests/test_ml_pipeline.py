"""
Unit tests for the Vertex AI ML Pipeline
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from vertex_ai_pipeline import ESGRiskMLPipeline

class TestESGRiskMLPipeline:

    @pytest.fixture
    def sample_data(self):
        """Create sample training data"""
        return pd.DataFrame({
            'supplier_id': ['SUP001', 'SUP002', 'SUP003', 'SUP004'],
            'supplier_name': ['Supplier A', 'Supplier B', 'Supplier C', 'Supplier D'],
            'country': ['USA', 'Germany', 'China', 'USA'],
            'industry_sector': ['Technology', 'Manufacturing', 'Energy', 'Technology'],
            'esg_score': [75.0, 45.0, 30.0, 82.0],
            'carbon_footprint': [1200.0, 2500.0, 4000.0, 800.0],
            'overall_esg_score': [78.0, 42.0, 28.0, 85.0],
            'environmental_score': [80.0, 40.0, 25.0, 88.0],
            'social_score': [76.0, 44.0, 30.0, 82.0],
            'governance_score': [78.0, 42.0, 29.0, 85.0],
            'scope_1_emissions': [500.0, 1200.0, 2000.0, 300.0],
            'scope_2_emissions': [400.0, 800.0, 1500.0, 250.0],
            'scope_3_emissions': [300.0, 500.0, 500.0, 250.0],
            'verification_status': ['Verified', 'Not Verified', 'Verified', 'Verified'],
            'compliance_status': ['COMPLIANT', 'NON_COMPLIANT', 'NON_COMPLIANT', 'COMPLIANT'],
            'risk_category': ['LOW_RISK', 'MEDIUM_RISK', 'HIGH_RISK', 'LOW_RISK'],
            'compliance_violation': [0, 1, 1, 0]
        })

    @pytest.fixture
    def ml_pipeline(self):
        with patch('google.cloud.bigquery.Client'):
            with patch('google.cloud.aiplatform.init'):
                return ESGRiskMLPipeline('test-project', 'us-central1')

    def test_initialization(self, ml_pipeline):
        """Test ML pipeline initialization"""
        assert ml_pipeline.project_id == 'test-project'
        assert ml_pipeline.location == 'us-central1'
        assert ml_pipeline.bq_client is not None

    def test_preprocess_data(self, ml_pipeline, sample_data):
        """Test data preprocessing"""

        X, y, features = ml_pipeline.preprocess_data(sample_data)

        # Check shapes
        assert X.shape[0] == len(sample_data)
        assert X.shape[1] > 0
        assert len(y) == len(sample_data)

        # Check that encoders are created
        assert hasattr(ml_pipeline, 'encoders')
        assert 'country' in ml_pipeline.encoders
        assert 'risk' in ml_pipeline.encoders

        # Check feature names
        assert isinstance(features, list)
        assert len(features) > 0

    def test_train_esg_risk_model(self, ml_pipeline, sample_data):
        """Test ESG risk model training"""

        X, y, features = ml_pipeline.preprocess_data(sample_data)
        model = ml_pipeline.train_esg_risk_model(X, y, features)

        # Check that model is trained
        assert model is not None
        assert hasattr(model, 'predict')

        # Test prediction
        predictions = model.predict(X)
        assert len(predictions) == len(X)

    def test_train_compliance_violation_model(self, ml_pipeline, sample_data):
        """Test compliance violation model training"""

        ml_pipeline.preprocess_data(sample_data)  # Initialize encoders
        model = ml_pipeline.train_compliance_violation_model(sample_data)

        # Check that model is trained
        assert model is not None
        assert hasattr(model, 'predict')

    @patch('google.cloud.aiplatform.Model.upload')
    @patch('joblib.dump')
    def test_deploy_model_to_vertex_ai(self, mock_joblib_dump, mock_model_upload, ml_pipeline, sample_data):
        """Test model deployment to Vertex AI"""

        # Mock the model upload
        mock_model = Mock()
        mock_endpoint = Mock()
        mock_endpoint.resource_name = 'test-endpoint-resource'
        mock_model.deploy.return_value = mock_endpoint
        mock_model_upload.return_value = mock_model

        # Create and deploy a simple model
        X, y, features = ml_pipeline.preprocess_data(sample_data)
        model = ml_pipeline.train_esg_risk_model(X, y, features)

        endpoint_name = ml_pipeline.deploy_model_to_vertex_ai(model, 'test-model')

        # Assertions
        assert endpoint_name == 'test-endpoint-resource'
        mock_joblib_dump.assert_called_once()
        mock_model_upload.assert_called_once()
        mock_model.deploy.assert_called_once()

if __name__ == '__main__':
    pytest.main([__file__])
