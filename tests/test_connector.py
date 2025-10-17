"""
Unit tests for the ESG Supply Chain Connector
"""

import pytest
import unittest.mock as mock
from datetime import datetime
from connector import ESGSupplyChainConnector, ESGDataSource

class TestESGSupplyChainConnector:

    @pytest.fixture
    def connector_config(self):
        return {
            'supply_chain_api_key': 'test_key_1',
            'esg_ratings_api_key': 'test_key_2',
            'carbon_api_key': 'test_key_3'
        }

    @pytest.fixture
    def connector(self, connector_config):
        return ESGSupplyChainConnector(connector_config)

    def test_initialization(self, connector, connector_config):
        """Test connector initialization"""
        assert connector.config == connector_config
        assert len(connector.api_sources) == 3

    def test_data_source_configuration(self, connector):
        """Test data source configuration"""
        sources = connector.api_sources

        # Check that all expected sources are configured
        source_names = [source.name for source in sources]
        assert 'supply_chain_tracker' in source_names
        assert 'esg_ratings' in source_names
        assert 'carbon_tracker' in source_names

    @mock.patch('requests.get')
    def test_extract_supply_chain_data(self, mock_get, connector):
        """Test supply chain data extraction"""

        # Mock API response
        mock_response = mock.Mock()
        mock_response.json.return_value = {
            'supply_chain_records': [
                {
                    'id': 'test_id_1',
                    'supplier_name': 'Test Supplier',
                    'supplier_id': 'SUP001',
                    'country': 'USA',
                    'industry_sector': 'Technology',
                    'esg_score': 75.5,
                    'carbon_footprint_tons': 1250.0,
                    'certifications': ['ISO14001', 'B-Corp'],
                    'risk_level': 'LOW_RISK',
                    'compliance_status': 'COMPLIANT',
                    'last_audit_date': '2024-01-15'
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        # Get the first supply chain source
        supply_chain_source = next(
            source for source in connector.api_sources 
            if source.data_type == 'supply_chain'
        )

        # Extract data
        result = connector.extract_supply_chain_data(supply_chain_source)

        # Assertions
        assert len(result) == 1
        record = result[0]
        assert record['supplier_name'] == 'Test Supplier'
        assert record['esg_score'] == 75.5
        assert record['risk_level'] == 'LOW_RISK'
        assert record['data_source'] == 'supply_chain_tracker'

    @mock.patch('requests.get')
    def test_extract_esg_ratings_data(self, mock_get, connector):
        """Test ESG ratings data extraction"""

        # Mock API response
        mock_response = mock.Mock()
        mock_response.json.return_value = {
            'ratings': [
                {
                    'company_id': 'COM001',
                    'company_name': 'Test Company',
                    'ticker': 'TEST',
                    'overall_score': 68.2,
                    'environmental_score': 72.1,
                    'social_score': 65.4,
                    'governance_score': 67.1,
                    'rating_agency': 'MSCI',
                    'rating_date': '2024-01-01',
                    'industry': 'Technology',
                    'market_cap': 50000000000
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        # Get ESG ratings source
        esg_source = next(
            source for source in connector.api_sources 
            if source.data_type == 'esg_ratings'
        )

        # Extract data
        result = connector.extract_esg_ratings_data(esg_source)

        # Assertions
        assert len(result) == 1
        record = result[0]
        assert record['company_name'] == 'Test Company'
        assert record['overall_esg_score'] == 68.2
        assert record['rating_agency'] == 'MSCI'

    def test_missing_api_keys(self):
        """Test connector behavior with missing API keys"""

        config = {}  # No API keys
        connector = ESGSupplyChainConnector(config)

        # Should have no data sources configured
        assert len(connector.api_sources) == 0

if __name__ == '__main__':
    pytest.main([__file__])
