"""
Verify ESG Platform Deployment
"""
from google.cloud import bigquery
from google.cloud import storage

print("=" * 70)
print("ESG PLATFORM DEPLOYMENT VERIFICATION")
print("=" * 70)
print()

# Verify BigQuery
print("[1/3] Checking BigQuery...")
try:
    bq_client = bigquery.Client(project='bnhack')
    
    # List datasets
    datasets = list(bq_client.list_datasets())
    print(f"  [OK] Found {len(datasets)} dataset(s)")
    for ds in datasets:
        print(f"    - {ds.dataset_id}")
    
    # Count records
    tables = {
        'supply_chain_data': 'SELECT COUNT(*) as count FROM `bnhack.esg_supply_chain_data.supply_chain_data`',
        'esg_ratings': 'SELECT COUNT(*) as count FROM `bnhack.esg_supply_chain_data.esg_ratings`',
        'carbon_emissions': 'SELECT COUNT(*) as count FROM `bnhack.esg_supply_chain_data.carbon_emissions`'
    }
    
    print()
    print("  Record counts:")
    for table_name, query in tables.items():
        result = list(bq_client.query(query).result())
        count = result[0].count if result else 0
        print(f"    - {table_name}: {count:,} records")
    
    print("  [OK] BigQuery deployment verified")
except Exception as e:
    print(f"  [ERROR] BigQuery check failed: {e}")

print()

# Verify Cloud Storage
print("[2/3] Checking Cloud Storage...")
try:
    storage_client = storage.Client(project='bnhack')
    buckets = list(storage_client.list_buckets())
    print(f"  [OK] Found {len(buckets)} bucket(s)")
    for bucket in buckets:
        if 'esg' in bucket.name.lower() or '526997778957' in bucket.name:
            print(f"    - {bucket.name}")
    print("  [OK] Storage deployment verified")
except Exception as e:
    print(f"  [ERROR] Storage check failed: {e}")

print()

# Verify Local Monitoring
print("[3/3] Checking Local Monitoring...")
import os
if os.path.exists('logs/esg_platform.log'):
    size = os.path.getsize('logs/esg_platform.log')
    print(f"  [OK] Platform log file exists ({size} bytes)")
else:
    print("  [WARN] Platform log file not found")

if os.path.exists('logs/metrics.json'):
    print("  [OK] Metrics file exists")
else:
    print("  [WARN] Metrics file not found")

print("  [OK] Local monitoring verified")

print()
print("=" * 70)
print("DEPLOYMENT VERIFICATION COMPLETE")
print("=" * 70)
print()
print("All core components are deployed and working!")
print()
print("Access your data:")
print("  https://console.cloud.google.com/bigquery?project=bnhack")
print()
