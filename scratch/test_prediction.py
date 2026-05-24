import os
import sys
import django

# Setup django environment
sys.path.append(r'e:\All Projects\stock_dashboard\stock_dashboard')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_project.settings')
django.setup()

from dashboard import ml_utils

print("Testing prediction for AAPL...")
result = ml_utils.predict_stock('AAPL')
print(f"Result: {result.get('success', 'FAILED')}")
if 'error' in result:
    print(f"Error: {result['error']}")

print("\nTesting prediction for TCS...")
result = ml_utils.predict_stock('TCS')
print(f"Result: {result.get('success', 'FAILED')}")
if 'error' in result:
    print(f"Error: {result['error']}")
