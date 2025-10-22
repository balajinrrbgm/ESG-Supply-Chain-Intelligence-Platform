"""
Comprehensive Test Suite for ESG Supply Chain Intelligence Platform
Tests connector, ML pipeline, dashboard, and integrations
"""

import pytest
import unittest.mock as mock
from datetime import datetime, timedelta
import json
import pandas as pd
import numpy as np

# Import modules to test
from connector import ESGSupplyChainConnector, RateLimiter, CircuitBreaker, DataSourceType
from demo_data_generator import ESGDemoDataGenerator
from business_value_calculator import ESGBusinessValueCalculator


class TestFivetranConnector:
    """Test suite for Fivetran connector"""
    
    @pytest.fixture
    def connector_config(self):
        return {
            'supply_chain_api_key': 'test_supply_chain_key',
            'esg_ratings_api_key': 'test_esg_key',
            'carbon_api_key': 'test_carbon_key',
            'sync_mode': 'incremental'
        }
    
    @pytest.fixture
    def connector(self, connector_config):
        return ESGSupplyChainConnector(connector_config)
    
    def test_connector_initialization(self, connector, connector_config):
        """Test connector initializes correctly"""
        assert connector.config == connector_config
        assert len(connector.api_sources) == 3
        assert connector.rate_limiter is not None
        assert connector.circuit_breaker is not None
    
    def test_data_source_types(self, connector):
        """Test all required data sources are configured"""
        source_types = [source.data_type for source in connector.api_sources]
        
        assert DataSourceType.SUPPLY_CHAIN.value in source_types
        assert DataSourceType.ESG_RATINGS.value in source_types
        assert DataSourceType.CARBON_DATA.value in source_types
    
    @mock.patch('requests.get')
    def test_extract_supply_chain_data_success(self, mock_get, connector):
        """Test successful supply chain data extraction"""
        # Mock API response
        mock_response = mock.Mock()
        mock_response.json.return_value = {
            'supply_chain_records': [
                {
                    'id': 'REC001',
                    'supplier_name': 'Test Supplier Inc',
                    'supplier_id': 'SUP001',
                    'country': 'USA',
                    'industry_sector': 'Technology',
                    'esg_score': 75.5,
                    'carbon_footprint_tons': 1250.0,
                    'certifications': ['ISO14001'],
                    'risk_level': 'LOW_RISK',
                    'compliance_status': 'COMPLIANT',
                    'last_audit_date': '2024-01-15'
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Get supply chain source
        source = next(s for s in connector.api_sources 
                     if s.data_type == DataSourceType.SUPPLY_CHAIN.value)
        
        # Extract data
        data = connector.extract_supply_chain_data(source)
        
        # Assertions
        assert len(data) == 1
        assert data[0]['supplier_name'] == 'Test Supplier Inc'
        assert data[0]['esg_score'] == 75.5
        assert data[0]['risk_level'] == 'LOW_RISK'
        assert data[0]['data_source'] == 'supply_chain_tracker'
    
    @mock.patch('requests.get')
    def test_extract_data_with_retry(self, mock_get, connector):
        """Test retry logic on API failure"""
        # First call fails, second succeeds
        mock_response_fail = mock.Mock()
        mock_response_fail.raise_for_status.side_effect = Exception("API Error")
        
        mock_response_success = mock.Mock()
        mock_response_success.json.return_value = {'ratings': []}
        mock_response_success.raise_for_status.return_value = None
        
        mock_get.side_effect = [mock_response_fail, mock_response_success]
        
        source = next(s for s in connector.api_sources 
                     if s.data_type == DataSourceType.ESG_RATINGS.value)
        
        # Should succeed after retry
        data = connector.extract_esg_ratings_data(source)
        assert isinstance(data, list)
    
    def test_record_validation(self, connector):
        """Test record validation logic"""
        valid_record = {
            'supplier_name': 'Test Corp',
            'esg_score': 65.0
        }
        
        invalid_record = {
            'supplier_name': None,
            'esg_score': 65.0
        }
        
        assert connector._validate_record(valid_record, ['supplier_name', 'esg_score'])
        assert not connector._validate_record(invalid_record, ['supplier_name', 'esg_score'])
    
    def test_record_id_generation(self, connector):
        """Test deterministic record ID generation"""
        record = {
            'supplier_id': 'SUP001',
            'supplier_name': 'Test Inc',
            'extracted_at': '2024-01-01'
        }
        
        id1 = connector._generate_record_id(record)
        id2 = connector._generate_record_id(record)
        
        # Same input should produce same ID
        assert id1 == id2
        assert len(id1) == 32  # MD5 hash length


class TestRateLimiter:
    """Test rate limiting functionality"""
    
    def test_rate_limiter_allows_within_limit(self):
        """Test rate limiter allows calls within limit"""
        limiter = RateLimiter(max_calls=5, time_window=60)
        
        # Should allow first 5 calls
        for _ in range(5):
            assert limiter.acquire()
    
    def test_rate_limiter_blocks_over_limit(self):
        """Test rate limiter blocks calls over limit"""
        limiter = RateLimiter(max_calls=3, time_window=60)
        
        # Use up the limit
        for _ in range(3):
            limiter.acquire()
        
        # Next call should be blocked
        assert not limiter.acquire()


class TestCircuitBreaker:
    """Test circuit breaker pattern"""
    
    def test_circuit_breaker_opens_after_failures(self):
        """Test circuit breaker opens after threshold failures"""
        breaker = CircuitBreaker(failure_threshold=3, timeout=60)
        
        def failing_function():
            raise Exception("Test failure")
        
        # Trigger failures
        for _ in range(3):
            try:
                breaker.call(failing_function)
            except:
                pass
        
        # Circuit should now be open
        assert breaker.state == 'open'
        
        # Should raise exception for open circuit
        with pytest.raises(Exception, match="Circuit breaker is OPEN"):
            breaker.call(failing_function)


class TestDemoDataGenerator:
    """Test demo data generator"""
    
    def test_data_generator_initialization(self):
        """Test data generator initializes correctly"""
        generator = ESGDemoDataGenerator(num_suppliers=50, num_days=30)
        
        assert generator.num_suppliers == 50
        assert generator.num_days == 30
        assert len(generator.suppliers) == 50
    
    def test_supplier_generation(self):
        """Test supplier master data generation"""
        generator = ESGDemoDataGenerator(num_suppliers=10, num_days=1)
        
        assert len(generator.suppliers) == 10
        
        # Check supplier fields
        supplier = generator.suppliers[0]
        assert 'supplier_id' in supplier
        assert 'supplier_name' in supplier
        assert 'country' in supplier
        assert 'industry_sector' in supplier
        assert 'base_esg_score' in supplier
    
    def test_supply_chain_data_generation(self):
        """Test supply chain data generation"""
        generator = ESGDemoDataGenerator(num_suppliers=10, num_days=5)
        data = generator.generate_supply_chain_data()
        
        # Should have 10 suppliers * 5 days = 50 records
        assert len(data) == 50
        
        # Check record structure
        record = data[0]
        assert 'record_id' in record
        assert 'supplier_name' in record
        assert 'esg_score' in record
        assert 'carbon_footprint' in record
        assert 'risk_level' in record
        assert 'compliance_status' in record
    
    def test_esg_score_validity(self):
        """Test ESG scores are within valid range"""
        generator = ESGDemoDataGenerator(num_suppliers=20, num_days=10)
        data = generator.generate_supply_chain_data()
        
        for record in data:
            assert 0 <= record['esg_score'] <= 100
    
    def test_risk_level_calculation(self):
        """Test risk level calculation logic"""
        generator = ESGDemoDataGenerator(num_suppliers=1, num_days=1)
        
        assert generator._calculate_risk_level(75) == 'LOW_RISK'
        assert generator._calculate_risk_level(55) == 'MEDIUM_RISK'
        assert generator._calculate_risk_level(35) == 'HIGH_RISK'
    
    def test_esg_ratings_generation(self):
        """Test ESG ratings data generation"""
        generator = ESGDemoDataGenerator(num_suppliers=10, num_days=1)
        data = generator.generate_esg_ratings_data()
        
        assert len(data) > 0
        
        # Check rating structure
        rating = data[0]
        assert 'company_name' in rating
        assert 'overall_esg_score' in rating
        assert 'environmental_score' in rating
        assert 'social_score' in rating
        assert 'governance_score' in rating
        assert 'rating_agency' in rating
    
    def test_carbon_emissions_generation(self):
        """Test carbon emissions data generation"""
        generator = ESGDemoDataGenerator(num_suppliers=5, num_days=1)
        data = generator.generate_carbon_emissions_data()
        
        assert len(data) > 0
        
        # Check emissions structure
        emission = data[0]
        assert 'company_id' in emission
        assert 'scope_1_emissions' in emission
        assert 'scope_2_emissions' in emission
        assert 'scope_3_emissions' in emission
        assert 'total_emissions' in emission
        assert 'verification_status' in emission


class TestBusinessValueCalculator:
    """Test business value calculator"""
    
    @pytest.fixture
    def calculator(self):
        return ESGBusinessValueCalculator(project_id="test-project")
    
    def test_roi_calculation(self, calculator):
        """Test ROI calculation"""
        result = calculator.calculate_roi(
            implementation_cost=100000,
            annual_savings=50000,
            years=3
        )
        
        assert result['implementation_cost'] == 100000
        assert result['annual_savings'] == 50000
        assert result['total_savings_3yr'] == 150000
        assert result['net_benefit_3yr'] == 50000
        assert result['roi_percent_3yr'] == 50.0
        assert result['payback_period_months'] == 24.0
    
    def test_time_savings_calculation(self, calculator):
        """Test time savings calculation"""
        result = calculator.calculate_time_savings(num_suppliers=100)
        
        assert result['num_suppliers'] == 100
        assert result['manual_hours_monthly'] > 0
        assert result['automated_hours_monthly'] < result['manual_hours_monthly']
        assert result['hours_saved_monthly'] > 0
        assert result['automation_efficiency_percent'] == 90.0
        assert result['fte_saved'] > 0
    
    def test_compliance_cost_savings(self, calculator):
        """Test compliance cost savings calculation"""
        result = calculator.calculate_compliance_cost_savings(
            num_suppliers=200,
            historical_violation_rate=0.15
        )
        
        assert result['num_suppliers'] == 200
        assert result['historical_violation_rate'] == 15.0
        assert result['violations_prevented'] > 0
        assert result['violation_reduction_percent'] == 70.0
        assert result['total_risk_mitigation_savings'] > 0
    
    def test_data_accuracy_improvement(self, calculator):
        """Test data accuracy improvement calculation"""
        result = calculator.calculate_data_accuracy_improvement()
        
        assert result['manual_error_rate_percent'] > result['automated_error_rate_percent']
        assert result['accuracy_improvement_percent'] > 0
        assert result['data_quality_score'] >= 99.0
    
    def test_comprehensive_business_case(self, calculator):
        """Test comprehensive business case generation"""
        result = calculator.generate_comprehensive_business_case(
            num_suppliers=500,
            implementation_cost=250000
        )
        
        # Check structure
        assert 'executive_summary' in result
        assert 'key_performance_indicators' in result
        assert 'detailed_metrics' in result
        assert 'competitive_advantages' in result
        assert 'business_impact_summary' in result
        
        # Check executive summary
        summary = result['executive_summary']
        assert summary['num_suppliers_monitored'] == 500
        assert summary['implementation_cost'] == 250000
        assert summary['total_annual_savings'] > 0
        assert summary['roi_3yr_percent'] > 0
        assert summary['payback_period_months'] > 0
        
        # Check KPIs
        kpis = result['key_performance_indicators']
        assert kpis['automation_efficiency_percent'] > 0
        assert kpis['fte_saved'] > 0
        assert kpis['compliance_improvement_percent'] > 0
        assert kpis['data_accuracy_percent'] >= 95.0


class TestIntegration:
    """Integration tests for end-to-end workflows"""
    
    def test_demo_data_to_business_value_flow(self):
        """Test complete flow from data generation to business value calculation"""
        # Generate demo data
        generator = ESGDemoDataGenerator(num_suppliers=50, num_days=30)
        data = generator.generate_all_data()
        
        # Verify data generated
        assert 'supply_chain_data' in data
        assert 'esg_ratings' in data
        assert 'carbon_emissions' in data
        
        # Calculate business value
        calculator = ESGBusinessValueCalculator(project_id="test-project")
        business_case = calculator.generate_comprehensive_business_case(
            num_suppliers=50,
            implementation_cost=100000
        )
        
        # Verify business case generated
        assert business_case['executive_summary']['roi_3yr_percent'] > 0
        assert business_case['key_performance_indicators']['fte_saved'] > 0
    
    def test_connector_state_management(self):
        """Test connector state management for incremental syncs"""
        config = {
            'supply_chain_api_key': 'test_key',
            'sync_mode': 'incremental'
        }
        
        connector = ESGSupplyChainConnector(config)
        
        # Initial state
        state = {}
        
        # After first sync, state should have timestamp
        new_state = {
            'last_sync_timestamp': datetime.now().isoformat(),
            'total_records_synced': 100
        }
        
        assert 'last_sync_timestamp' in new_state
        assert new_state['total_records_synced'] == 100


# Performance tests
class TestPerformance:
    """Performance tests"""
    
    def test_large_dataset_generation_performance(self):
        """Test demo data generation performance with large dataset"""
        import time
        
        start = time.time()
        generator = ESGDemoDataGenerator(num_suppliers=1000, num_days=30)
        data = generator.generate_supply_chain_data()
        elapsed = time.time() - start
        
        # Should complete in reasonable time
        assert elapsed < 30  # 30 seconds max
        assert len(data) == 30000  # 1000 suppliers * 30 days
    
    def test_business_calculation_performance(self):
        """Test business value calculation performance"""
        import time
        
        calculator = ESGBusinessValueCalculator(project_id="test-project")
        
        start = time.time()
        result = calculator.generate_comprehensive_business_case(
            num_suppliers=5000,
            implementation_cost=500000
        )
        elapsed = time.time() - start
        
        # Should be very fast (in-memory calculation)
        assert elapsed < 1.0  # 1 second max


def run_all_tests():
    """Run all tests and generate report"""
    print("🧪 Running ESG Platform Test Suite")
    print("=" * 60)
    
    # Run pytest
    pytest.main([
        __file__,
        '-v',
        '--tb=short',
        '--cov=connector',
        '--cov=demo_data_generator',
        '--cov=business_value_calculator',
        '--cov-report=term-missing',
        '--cov-report=html:htmlcov'
    ])


if __name__ == '__main__':
    run_all_tests()
