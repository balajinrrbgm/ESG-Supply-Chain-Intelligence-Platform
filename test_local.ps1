# Quick Test and Validation Script
# Tests the platform locally before GCP deployment

Write-Host "🧪 ESG Platform - Quick Test Suite" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Continue"
$testsPassed = 0
$testsFailed = 0

# Test 1: Python Environment
Write-Host "Test 1: Python Environment..." -NoNewline
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python 3\.(9|1[0-9])") {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL (Need Python 3.9+)" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 2: Required Files Exist
Write-Host "Test 2: Required Files..." -NoNewline
$requiredFiles = @(
    "connector.py",
    "connector.yaml",
    "bigquery_setup.py",
    "vertex_ai_pipeline.py",
    "dashboard.py",
    "demo_data_generator.py",
    "business_value_calculator.py",
    "monitoring.py",
    "ai_advanced_pipeline.py",
    "requirements.txt",
    "DEPLOYMENT_GUIDE.md",
    "deploy.ps1"
)

$allFilesExist = $true
foreach ($file in $requiredFiles) {
    if (-not (Test-Path $file)) {
        $allFilesExist = $false
        Write-Host ""
        Write-Host "  Missing: $file" -ForegroundColor Yellow
    }
}

if ($allFilesExist) {
    Write-Host " ✓ PASS" -ForegroundColor Green
    $testsPassed++
} else {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 3: Demo Data Generator
Write-Host "Test 3: Demo Data Generator..." -NoNewline
try {
    python -c "from demo_data_generator import ESGDemoDataGenerator; g = ESGDemoDataGenerator(10, 5); assert len(g.suppliers) == 10" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 4: Business Value Calculator
Write-Host "Test 4: Business Value Calculator..." -NoNewline
try {
    python -c "from business_value_calculator import ESGBusinessValueCalculator; c = ESGBusinessValueCalculator('test'); r = c.calculate_roi(100000, 50000, 3); assert r['roi_percent_3yr'] == 50.0" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 5: Connector Components
Write-Host "Test 5: Connector Components..." -NoNewline
try {
    python -c "from connector import RateLimiter, CircuitBreaker; r = RateLimiter(5, 60); c = CircuitBreaker(3, 60); assert r.max_calls == 5" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 6: Data Generation End-to-End
Write-Host "Test 6: Data Generation E2E..." -NoNewline
try {
    python -c @"
from demo_data_generator import ESGDemoDataGenerator
g = ESGDemoDataGenerator(num_suppliers=20, num_days=10)
data = g.generate_all_data()
assert len(data['supply_chain_data']) == 200
assert len(data['esg_ratings']) > 0
assert len(data['carbon_emissions']) > 0
print('OK')
"@ 2>&1 | Out-Null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 7: ROI Calculations
Write-Host "Test 7: ROI Calculations..." -NoNewline
try {
    python -c @"
from business_value_calculator import ESGBusinessValueCalculator
calc = ESGBusinessValueCalculator('test-project')
result = calc.generate_comprehensive_business_case(num_suppliers=100, implementation_cost=100000)
assert result['executive_summary']['roi_3yr_percent'] > 0
assert 'key_performance_indicators' in result
print('OK')
"@ 2>&1 | Out-Null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 8: Connector Schema
Write-Host "Test 8: Connector Schema..." -NoNewline
try {
    python -c @"
from connector import schema
s = schema({})
assert len(s) == 3
assert s[0]['table'] == 'supply_chain_data'
assert 'primary_key' in s[0]
print('OK')
"@ 2>&1 | Out-Null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Summary
Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "Test Summary:" -ForegroundColor Cyan
Write-Host "  Passed: $testsPassed" -ForegroundColor Green
Write-Host "  Failed: $testsFailed" -ForegroundColor Red
Write-Host "  Total:  $($testsPassed + $testsFailed)" -ForegroundColor White
Write-Host "=" * 60 -ForegroundColor Cyan

if ($testsFailed -eq 0) {
    Write-Host ""
    Write-Host "✅ All tests passed! Ready for GCP deployment." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next step: Run deployment script" -ForegroundColor Cyan
    Write-Host "  .\deploy.ps1 -ProjectId YOUR_PROJECT_ID" -ForegroundColor White
    Write-Host ""
    exit 0
} else {
    Write-Host ""
    Write-Host "⚠️  Some tests failed. Please fix issues before deployment." -ForegroundColor Yellow
    Write-Host ""
    exit 1
}
