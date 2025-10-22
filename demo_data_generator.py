"""
Demo Data Generator for ESG Supply Chain Intelligence Platform
Generates realistic synthetic data for testing and demonstration purposes

Features:
- Realistic ESG scores with industry-specific distributions
- Correlated carbon emissions data
- Compliance status based on ESG performance
- Geographic and industry diversity
- Time-series data with trends
"""

import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import uuid


class ESGDemoDataGenerator:
    """Generate realistic demo data for ESG supply chain platform"""
    
    # Industry sectors with typical ESG score ranges
    INDUSTRIES = {
        'Technology': (60, 85),
        'Manufacturing': (45, 70),
        'Energy': (35, 60),
        'Financial Services': (55, 80),
        'Healthcare': (60, 82),
        'Retail': (50, 75),
        'Transportation': (40, 65),
        'Agriculture': (45, 70),
        'Construction': (40, 68),
        'Telecommunications': (58, 78)
    }
    
    COUNTRIES = [
        'USA', 'China', 'Germany', 'Japan', 'India', 'UK', 'France',
        'Brazil', 'Canada', 'Australia', 'South Korea', 'Mexico',
        'Netherlands', 'Singapore', 'Sweden', 'Switzerland'
    ]
    
    COMPANY_PREFIXES = [
        'Global', 'Advanced', 'Integrated', 'Premier', 'United',
        'National', 'International', 'Worldwide', 'Supreme', 'Elite'
    ]
    
    COMPANY_SUFFIXES = [
        'Industries', 'Corp', 'Group', 'Solutions', 'Systems',
        'Technologies', 'Manufacturing', 'Enterprises', 'Partners', 'Holdings'
    ]
    
    CERTIFICATIONS = [
        'ISO14001', 'ISO45001', 'B-Corp', 'Fair Trade', 'LEED',
        'Carbon Neutral', 'SA8000', 'OHSAS 18001', 'ISO 26000', 'EcoVadis Gold'
    ]
    
    RATING_AGENCIES = ['MSCI', 'Sustainalytics', 'CDP', 'FTSE Russell', 'Refinitiv']
    
    def __init__(self, num_suppliers: int = 100, num_days: int = 90):
        self.num_suppliers = num_suppliers
        self.num_days = num_days
        self.suppliers = self._generate_suppliers()
    
    def _generate_company_name(self) -> str:
        """Generate a realistic company name"""
        prefix = random.choice(self.COMPANY_PREFIXES)
        suffix = random.choice(self.COMPANY_SUFFIXES)
        return f"{prefix} {suffix}"
    
    def _generate_suppliers(self) -> List[Dict[str, Any]]:
        """Generate supplier master data"""
        suppliers = []
        
        for i in range(self.num_suppliers):
            industry = random.choice(list(self.INDUSTRIES.keys()))
            esg_min, esg_max = self.INDUSTRIES[industry]
            base_esg_score = random.uniform(esg_min, esg_max)
            
            supplier = {
                'supplier_id': f'SUP{i+1:04d}',
                'supplier_name': self._generate_company_name(),
                'country': random.choice(self.COUNTRIES),
                'industry_sector': industry,
                'base_esg_score': base_esg_score,
                'ticker': ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=4)) if random.random() > 0.3 else None
            }
            
            suppliers.append(supplier)
        
        return suppliers
    
    def _calculate_risk_level(self, esg_score: float) -> str:
        """Determine risk level based on ESG score"""
        if esg_score >= 70:
            return 'LOW_RISK'
        elif esg_score >= 50:
            return 'MEDIUM_RISK'
        else:
            return 'HIGH_RISK'
    
    def _calculate_compliance_status(self, esg_score: float) -> str:
        """Determine compliance status based on ESG score with some randomness"""
        if esg_score >= 60:
            return 'COMPLIANT' if random.random() > 0.05 else 'UNDER_REVIEW'
        elif esg_score >= 40:
            return random.choice(['COMPLIANT', 'UNDER_REVIEW', 'NON_COMPLIANT'])
        else:
            return 'NON_COMPLIANT' if random.random() > 0.2 else 'UNDER_REVIEW'
    
    def generate_supply_chain_data(self) -> List[Dict[str, Any]]:
        """Generate supply chain records over time"""
        records = []
        
        for day in range(self.num_days):
            date = datetime.now() - timedelta(days=self.num_days - day)
            
            for supplier in self.suppliers:
                # Add some variance to the base ESG score over time
                score_variance = random.uniform(-5, 5)
                trend = (day / self.num_days) * random.uniform(-10, 10)  # Long-term trend
                esg_score = max(0, min(100, supplier['base_esg_score'] + score_variance + trend))
                
                # Carbon footprint correlated with industry and ESG score (inverse)
                base_carbon = {
                    'Energy': 5000,
                    'Manufacturing': 3000,
                    'Transportation': 4000,
                    'Technology': 800,
                    'Financial Services': 500
                }.get(supplier['industry_sector'], 2000)
                
                carbon_multiplier = (100 - esg_score) / 50  # Lower ESG = higher carbon
                carbon_footprint = base_carbon * carbon_multiplier * random.uniform(0.8, 1.2)
                
                # Random certifications
                num_certs = max(0, int((esg_score - 30) / 10))
                certifications = random.sample(self.CERTIFICATIONS, min(num_certs, len(self.CERTIFICATIONS)))
                
                record = {
                    'record_id': f"{supplier['supplier_id']}_{date.strftime('%Y%m%d')}",
                    'supplier_name': supplier['supplier_name'],
                    'supplier_id': supplier['supplier_id'],
                    'country': supplier['country'],
                    'industry_sector': supplier['industry_sector'],
                    'esg_score': round(esg_score, 2),
                    'carbon_footprint': round(carbon_footprint, 2),
                    'certifications': json.dumps(certifications),
                    'risk_level': self._calculate_risk_level(esg_score),
                    'compliance_status': self._calculate_compliance_status(esg_score),
                    'last_audit_date': (date - timedelta(days=random.randint(30, 365))).strftime('%Y-%m-%d'),
                    'extracted_at': date.isoformat(),
                    'data_source': 'demo_generator'
                }
                
                records.append(record)
        
        return records
    
    def generate_esg_ratings_data(self) -> List[Dict[str, Any]]:
        """Generate ESG ratings from different agencies"""
        records = []
        
        for supplier in self.suppliers:
            # Generate ratings from 1-3 agencies
            num_agencies = random.randint(1, 3)
            agencies = random.sample(self.RATING_AGENCIES, num_agencies)
            
            for agency in agencies:
                # Agency ratings have slight variations
                agency_bias = random.uniform(-5, 5)
                overall_score = max(0, min(100, supplier['base_esg_score'] + agency_bias))
                
                # Component scores sum to overall (with some variance)
                env_score = overall_score * random.uniform(0.25, 0.40)
                social_score = overall_score * random.uniform(0.25, 0.40)
                gov_score = overall_score - env_score - social_score
                
                # Market cap based on industry
                market_cap_ranges = {
                    'Technology': (10e9, 500e9),
                    'Financial Services': (5e9, 300e9),
                    'Energy': (8e9, 400e9)
                }
                min_cap, max_cap = market_cap_ranges.get(supplier['industry_sector'], (1e9, 50e9))
                market_cap = random.uniform(min_cap, max_cap)
                
                rating_date = datetime.now() - timedelta(days=random.randint(1, 180))
                
                record = {
                    'company_id': supplier['supplier_id'],
                    'company_name': supplier['supplier_name'],
                    'ticker': supplier['ticker'],
                    'overall_esg_score': round(overall_score, 2),
                    'environmental_score': round(env_score, 2),
                    'social_score': round(social_score, 2),
                    'governance_score': round(gov_score, 2),
                    'rating_agency': agency,
                    'rating_date': rating_date.strftime('%Y-%m-%d'),
                    'industry': supplier['industry_sector'],
                    'market_cap': round(market_cap, 2),
                    'extracted_at': datetime.now().isoformat(),
                    'data_source': 'demo_generator'
                }
                
                records.append(record)
        
        return records
    
    def generate_carbon_emissions_data(self) -> List[Dict[str, Any]]:
        """Generate carbon emissions data by scope"""
        records = []
        
        # Generate quarterly reports for the past year
        quarters = ['Q1', 'Q2', 'Q3', 'Q4']
        years = [datetime.now().year - 1, datetime.now().year]
        
        for supplier in self.suppliers:
            for year in years:
                for quarter in quarters:
                    # Base emissions by industry
                    industry_base = {
                        'Energy': (8000, 15000),
                        'Manufacturing': (4000, 8000),
                        'Transportation': (5000, 10000),
                        'Technology': (500, 1500),
                        'Financial Services': (200, 800)
                    }
                    
                    scope_1_range = industry_base.get(supplier['industry_sector'], (1000, 5000))
                    scope_1 = random.uniform(*scope_1_range)
                    scope_2 = scope_1 * random.uniform(0.3, 0.7)
                    scope_3 = scope_1 * random.uniform(1.5, 3.0)  # Scope 3 typically largest
                    
                    total = scope_1 + scope_2 + scope_3
                    
                    # Verification status based on company size (market cap proxy)
                    verification_options = ['Verified', 'Self-Reported', 'Third-Party Audited']
                    verification = random.choices(
                        verification_options,
                        weights=[0.5, 0.3, 0.2]
                    )[0]
                    
                    record = {
                        'company_id': supplier['supplier_id'],
                        'facility_id': f"{supplier['supplier_id']}_FAC01",
                        'reporting_period': f"{year}-{quarter}",
                        'scope_1_emissions': round(scope_1, 2),
                        'scope_2_emissions': round(scope_2, 2),
                        'scope_3_emissions': round(scope_3, 2),
                        'total_emissions': round(total, 2),
                        'verification_status': verification,
                        'methodology': 'GHG Protocol',
                        'country': supplier['country'],
                        'facility_type': 'Primary Operations',
                        'extracted_at': datetime.now().isoformat(),
                        'data_source': 'demo_generator'
                    }
                    
                    records.append(record)
        
        return records
    
    def generate_all_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Generate all demo data"""
        return {
            'supply_chain_data': self.generate_supply_chain_data(),
            'esg_ratings': self.generate_esg_ratings_data(),
            'carbon_emissions': self.generate_carbon_emissions_data()
        }
    
    def save_to_json(self, output_dir: str = 'demo_data'):
        """Save generated data to JSON files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        data = self.generate_all_data()
        
        for table_name, records in data.items():
            filepath = os.path.join(output_dir, f'{table_name}.json')
            with open(filepath, 'w') as f:
                json.dump(records, f, indent=2)
            print(f"✅ Saved {len(records)} records to {filepath}")
    
    def load_to_bigquery(self, project_id: str, dataset_name: str = 'esg_supply_chain_data'):
        """Load demo data directly to BigQuery"""
        from google.cloud import bigquery
        
        client = bigquery.Client(project=project_id)
        data = self.generate_all_data()
        
        for table_name, records in data.items():
            table_id = f"{project_id}.{dataset_name}.{table_name}"
            
            # Load data
            job_config = bigquery.LoadJobConfig(
                write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
                source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            )
            
            job = client.load_table_from_json(records, table_id, job_config=job_config)
            job.result()  # Wait for completion
            
            print(f"✅ Loaded {len(records)} records to {table_id}")


def main():
    """Generate demo data"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate ESG demo data')
    parser.add_argument('--suppliers', type=int, default=100, help='Number of suppliers')
    parser.add_argument('--days', type=int, default=90, help='Number of days of historical data')
    parser.add_argument('--output', type=str, default='demo_data', help='Output directory')
    parser.add_argument('--bigquery', action='store_true', help='Load directly to BigQuery')
    parser.add_argument('--project-id', type=str, help='GCP Project ID (required for BigQuery load)')
    
    args = parser.parse_args()
    
    print(f"🏭 Generating demo data for {args.suppliers} suppliers over {args.days} days...")
    
    generator = ESGDemoDataGenerator(num_suppliers=args.suppliers, num_days=args.days)
    
    if args.bigquery:
        if not args.project_id:
            print("❌ --project-id required for BigQuery load")
            return
        print(f"📊 Loading data to BigQuery project: {args.project_id}")
        generator.load_to_bigquery(args.project_id)
    else:
        generator.save_to_json(args.output)
    
    print("✅ Demo data generation complete!")


if __name__ == '__main__':
    main()
