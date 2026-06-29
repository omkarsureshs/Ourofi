#!/usr/bin/env python
"""
Fix RELIANCE security_id in database from RELIANCEINDS to RELIANCE
for Google Finance compatibility.
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stocksage.settings')
django.setup()

from api.models import Stock

# Check current RELIANCE entries
print("Checking Reliance stocks...")
reliance_stocks = Stock.objects.filter(name__icontains='Reliance')
for stock in reliance_stocks:
    print(f"  Found: code={stock.code}, name={stock.name}, security_id={stock.security_id}")

# Fix RELIANCEINDS to RELIANCE
try:
    reliance = Stock.objects.get(security_id='RELIANCEINDS')
    print(f"\nUpdating RELIANCE...")
    print(f"  Before: security_id = {reliance.security_id}")
    reliance.security_id = 'RELIANCE'
    reliance.save()
    print(f"  After: security_id = {reliance.security_id}")
    print("✓ RELIANCE updated successfully!")
except Stock.DoesNotExist:
    print("✗ RELIANCEINDS not found in database")
except Exception as e:
    print(f"✗ Error: {e}")
