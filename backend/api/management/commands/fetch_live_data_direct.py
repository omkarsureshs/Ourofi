from django.core.management.base import BaseCommand
from api.models import Stock
import requests
import json
from datetime import datetime
import time


class Command(BaseCommand):
    help = "Fetch actual live NSE stock data from multiple sources"

    def fetch_from_rapidapi(self, symbol):
        """
        Fetch stock data from RapidAPI (free tier available)
        """
        try:
            # Using a free financial data API
            # You can replace with your own API key
            url = f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}.NS"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"API Error: {str(e)}"))
            return None

    def fetch_from_nse_direct(self, symbol):
        """
        Fetch directly from NSE website using web scraping
        """
        try:
            # NSE website endpoint
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json'
            }
            
            # Try NSE market data API
            url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol}"
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                return data
            return None
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"NSE Direct Error: {str(e)}"))
            return None

    def parse_live_data(self, raw_data):
        """
        Parse raw API data into our format
        """
        if not raw_data:
            return None
            
        try:
            parsed = {}
            
            # Try parsing based on different API responses
            if 'quoteSummary' in raw_data:
                result = raw_data['quoteSummary']['result'][0]
                parsed['price'] = result.get('regularMarketPrice', {}).get('raw')
                parsed['pe'] = result.get('trailingPE', {}).get('raw')
                parsed['beta'] = result.get('beta', {}).get('raw')
                parsed['market_cap'] = result.get('marketCap', {}).get('raw')
            elif 'priceInfo' in raw_data:
                parsed['price'] = raw_data['priceInfo'].get('price')
                parsed['pe'] = raw_data['priceInfo'].get('pe')
                parsed['high'] = raw_data['priceInfo'].get('high')
                parsed['low'] = raw_data['priceInfo'].get('low')
            
            return parsed if parsed else None
        except:
            return None

    def handle(self, *args, **options):
        self.stdout.write("Fetching ACTUAL live NSE data...\n")
        
        stocks = Stock.objects.all()[:5]  # Test with first 5
        
        for stock in stocks:
            try:
                self.stdout.write(f"Fetching {stock.security_id}...", ending=" ")
                
                # Try NSE direct first
                data = self.fetch_from_nse_direct(stock.security_id)
                
                if data and 'priceInfo' in data:
                    price_info = data['priceInfo']
                    stock.day_high = price_info.get('high')
                    stock.day_low = price_info.get('low')
                    stock.previous_close = price_info.get('close')
                    stock.market_open = price_info.get('open')
                    stock.regular_market_volume = price_info.get('volume')
                    
                    if 'companyName' in data:
                        stock.long_name = data['companyName']
                    
                    stock.save()
                    self.stdout.write(self.style.SUCCESS(f"✓ Live data from NSE"))
                else:
                    self.stdout.write(self.style.WARNING(f"⚠ No fresh data"))
                
                time.sleep(0.5)
                
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"✗ {str(e)}"))
        
        self.stdout.write(self.style.SUCCESS("\n✅ Live data fetch complete!"))
