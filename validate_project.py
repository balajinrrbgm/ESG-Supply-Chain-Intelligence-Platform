#!/usr/bin/env python3
"""
Project Validation Script for ESG Supply Chain Intelligence Platform
Checks all components are ready for GCP deployment
"""

import os
import sys
from pathlib import Path

class ProjectValidator:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.errors = []
        self.warnings = []
        self.success_count = 0
        
    def validate_file_exists(self, filepath, description):
        """Check if a required file exists"""
        full_path = self.project_root / filepath
        if full_path.exists():
            print(f"✅ {description}: {filepath}")
            self.success_count += 1
            return True
        else:
            self.errors.append(f"❌ Missing {description}: {filepath}")
            return False
    
    def validate_file_not_empty(self, filepath, min_lines=10):
        """Check if file exists and has content"""
        full_path = self.project_root / filepath
        if not full_path.exists():
            return False
        
        with open(full_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if len(lines) < min_lines:
                self.warnings.append(f"⚠️  File may be incomplete: {filepath} ({len(lines)} lines)")
                return False
        return True
    
    def validate_python_syntax(self, filepath):
        """Check if Python file has valid syntax"""
        full_path = self.project_root / filepath
        if not full_path.exists():
            return False
        
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                compile(f.read(), str(full_path), 'exec')
            return True
        except SyntaxError as e:
            self.errors.append(f"❌ Syntax error in {filepath}: {e}")
            return False
    
    def run_validation(self):
        """Run all validation checks"""
        print("=" * 80)
        print("ESG SUPPLY CHAIN INTELLIGENCE PLATFORM - PROJECT VALIDATION")
        print("=" * 80)
        print()
        
        # 1. Core Fivetran Connector Files
        print("📋 FIVETRAN CONNECTOR COMPONENTS")
        print("-" * 80)
        self.validate_file_exists("connector.py", "Fivetran connector implementation")
        self.validate_file_exists("connector.yaml", "Fivetran connector manifest")
        self.validate_python_syntax("connector.py")
        print()
        
        # 2. Advanced AI Pipeline
        print("🤖 ADVANCED AI & ML COMPONENTS")
        print("-" * 80)
        self.validate_file_exists("ai_advanced_pipeline.py", "LLM/RAG/Agentic AI pipeline")
        self.validate_file_exists("vertex_ai_pipeline.py", "Vertex AI ML pipeline")
        self.validate_python_syntax("ai_advanced_pipeline.py")
        self.validate_python_syntax("vertex_ai_pipeline.py")
        print()
        
        # 3. Google Cloud Setup
        print("☁️  GOOGLE CLOUD PLATFORM SETUP")
        print("-" * 80)
        self.validate_file_exists("bigquery_setup.py", "BigQuery schema setup")
        self.validate_file_exists("monitoring.py", "Cloud Monitoring setup")
        self.validate_python_syntax("bigquery_setup.py")
        self.validate_python_syntax("monitoring.py")
        print()
        
        # 4. Dashboard & Visualization
        print("📊 DASHBOARD & VISUALIZATION")
        print("-" * 80)
        self.validate_file_exists("dashboard.py", "Flask dashboard application")
        self.validate_file_exists("templates/dashboard.html", "Dashboard HTML template")
        self.validate_python_syntax("dashboard.py")
        print()
        
        # 5. Demo & Business Value
        print("💰 DEMO DATA & BUSINESS VALUE")
        print("-" * 80)
        self.validate_file_exists("demo_data_generator.py", "Demo data generator")
        self.validate_file_exists("business_value_calculator.py", "Business value calculator")
        self.validate_python_syntax("demo_data_generator.py")
        self.validate_python_syntax("business_value_calculator.py")
        print()
        
        # 6. Testing Suite
        print("🧪 TESTING SUITE")
        print("-" * 80)
        self.validate_file_exists("tests/__init__.py", "Tests package init")
        self.validate_file_exists("tests/test_comprehensive.py", "Comprehensive test suite")
        self.validate_file_exists("tests/test_connector.py", "Connector tests")
        self.validate_file_exists("tests/test_ml_pipeline.py", "ML pipeline tests")
        self.validate_python_syntax("tests/test_comprehensive.py")
        print()
        
        # 7. Deployment Scripts
        print("🚀 DEPLOYMENT AUTOMATION")
        print("-" * 80)
        self.validate_file_exists("deploy.ps1", "PowerShell deployment script")
        self.validate_file_exists("test_local.ps1", "Local validation script")
        self.validate_file_exists("deploy.sh", "Bash deployment script (optional)")
        print()
        
        # 8. Documentation
        print("📚 DOCUMENTATION")
        print("-" * 80)
        self.validate_file_exists("README.md", "Project README")
        self.validate_file_exists("DEPLOYMENT_GUIDE.md", "Deployment guide")
        self.validate_file_exists("HACKATHON_SUBMISSION.md", "Hackathon submission doc")
        self.validate_file_exists("PROJECT_COMPLETE.md", "Project completion summary")
        self.validate_file_exists("docs/ARCHITECTURE.md", "Architecture documentation")
        print()
        
        # 9. Configuration Files
        print("⚙️  CONFIGURATION FILES")
        print("-" * 80)
        self.validate_file_exists("requirements.txt", "Python dependencies")
        self.validate_file_exists("config.env", "Environment configuration")
        self.validate_file_exists(".gitignore", "Git ignore rules")
        print()
        
        # 10. Check file sizes
        print("📏 FILE SIZE VALIDATION")
        print("-" * 80)
        important_files = [
            "connector.py",
            "ai_advanced_pipeline.py",
            "business_value_calculator.py",
            "monitoring.py",
            "tests/test_comprehensive.py",
            "DEPLOYMENT_GUIDE.md"
        ]
        
        for filepath in important_files:
            full_path = self.project_root / filepath
            if full_path.exists():
                size_kb = full_path.stat().st_size / 1024
                if size_kb < 1:
                    self.warnings.append(f"⚠️  File very small: {filepath} ({size_kb:.1f} KB)")
                else:
                    print(f"✅ {filepath}: {size_kb:.1f} KB")
                    self.success_count += 1
        print()
        
        # Summary
        print("=" * 80)
        print("VALIDATION SUMMARY")
        print("=" * 80)
        print(f"✅ Successful checks: {self.success_count}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        print(f"❌ Errors: {len(self.errors)}")
        print()
        
        if self.warnings:
            print("WARNINGS:")
            for warning in self.warnings:
                print(f"  {warning}")
            print()
        
        if self.errors:
            print("ERRORS:")
            for error in self.errors:
                print(f"  {error}")
            print()
            print("❌ PROJECT NOT READY FOR DEPLOYMENT")
            return False
        else:
            print("=" * 80)
            print("🎉 PROJECT VALIDATION SUCCESSFUL!")
            print("=" * 80)
            print()
            print("✅ All critical components are present and valid")
            print("✅ Ready for GCP deployment")
            print()
            print("NEXT STEPS:")
            print("1. Install dependencies: pip install -r requirements.txt")
            print("2. Run local tests: .\\test_local.ps1")
            print("3. Deploy to GCP: .\\deploy.ps1 -ProjectId YOUR_PROJECT_ID")
            print()
            return True

if __name__ == "__main__":
    validator = ProjectValidator()
    success = validator.run_validation()
    sys.exit(0 if success else 1)
