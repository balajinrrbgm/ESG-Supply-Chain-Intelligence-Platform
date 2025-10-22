@echo off
REM Quick Deployment Checklist for ESG Supply Chain Intelligence Platform
REM Run this before deploying to GCP

echo ========================================
echo ESG SUPPLY CHAIN INTELLIGENCE PLATFORM
echo Pre-Deployment Validation Checklist
echo ========================================
echo.

REM Check Python
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Python is installed
    python --version
) else (
    echo [ERROR] Python is not installed
    exit /b 1
)
echo.

REM Check files
echo [2/5] Checking critical files...
set files_ok=1

if exist connector.py (echo [OK] connector.py) else (echo [ERROR] connector.py missing & set files_ok=0)
if exist connector.yaml (echo [OK] connector.yaml) else (echo [ERROR] connector.yaml missing & set files_ok=0)
if exist ai_advanced_pipeline.py (echo [OK] ai_advanced_pipeline.py) else (echo [ERROR] ai_advanced_pipeline.py missing & set files_ok=0)
if exist demo_data_generator.py (echo [OK] demo_data_generator.py) else (echo [ERROR] demo_data_generator.py missing & set files_ok=0)
if exist business_value_calculator.py (echo [OK] business_value_calculator.py) else (echo [ERROR] business_value_calculator.py missing & set files_ok=0)
if exist monitoring.py (echo [OK] monitoring.py) else (echo [ERROR] monitoring.py missing & set files_ok=0)
if exist deploy.ps1 (echo [OK] deploy.ps1) else (echo [ERROR] deploy.ps1 missing & set files_ok=0)
if exist requirements.txt (echo [OK] requirements.txt) else (echo [ERROR] requirements.txt missing & set files_ok=0)
if exist DEPLOYMENT_GUIDE.md (echo [OK] DEPLOYMENT_GUIDE.md) else (echo [ERROR] DEPLOYMENT_GUIDE.md missing & set files_ok=0)

if %files_ok% equ 0 (
    echo [ERROR] Some critical files are missing
    exit /b 1
)
echo.

REM Check GCP CLI
echo [3/5] Checking gcloud CLI...
gcloud --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] gcloud CLI is installed
) else (
    echo [WARNING] gcloud CLI is not installed
    echo [INFO] Download from: https://cloud.google.com/sdk/docs/install
    echo [INFO] Required for GCP deployment
)
echo.

REM Count files
echo [4/5] Project statistics...
for /f %%i in ('dir /s /b *.py ^| find /c /v ""') do echo [INFO] Python files: %%i
for /f %%i in ('dir /s /b *.md ^| find /c /v ""') do echo [INFO] Documentation files: %%i
echo.

REM Display next steps
echo [5/5] Next Steps:
echo ========================================
echo.
echo STEP 1: Install Dependencies (5 min)
echo   PowerShell: pip install -r requirements.txt
echo.
echo STEP 2: Run Local Tests (2 min)
echo   PowerShell: .\test_local.ps1
echo.
echo STEP 3: Deploy to GCP (20 min)
echo   PowerShell: .\deploy.ps1 -ProjectId YOUR_PROJECT_ID
echo.
echo STEP 4: Configure Fivetran
echo   - Upload connector.py and connector.yaml
echo   - Configure API keys
echo   - Set BigQuery destination
echo.
echo ========================================
echo VALIDATION COMPLETE!
echo Ready for deployment!
echo ========================================
echo.
echo For detailed instructions, see:
echo - DEPLOYMENT_GUIDE.md
echo - BUILD_STATUS.md
echo - PROJECT_COMPLETE.md
echo.

pause
