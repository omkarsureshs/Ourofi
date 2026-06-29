from django.db import models
from django.contrib.auth.models import User


class Stock(models.Model):
    code = models.CharField(max_length=10, unique=True)  # Security Code
    name = models.CharField(max_length=255)  # Issuer Name
    security_id = models.CharField(max_length=40, unique=True, null=True, blank=True)  # Ensure security_id is unique
    
    # Financial Metrics
    market_cap = models.CharField(max_length=100, null=True, blank=True)  # Market Cap (e.g., "₹ 1.2T")
    pe_ratio = models.FloatField(null=True, blank=True)  # P/E Ratio
    trailing_pe = models.FloatField(null=True, blank=True)  # Trailing P/E Ratio
    forward_pe = models.FloatField(null=True, blank=True)  # Forward P/E Ratio
    beta = models.FloatField(null=True, blank=True)  # Beta value
    dividend_yield = models.FloatField(null=True, blank=True)  # Dividend Yield (%)
    price_to_book = models.FloatField(null=True, blank=True)  # Price to Book Ratio
    profit_margin = models.FloatField(null=True, blank=True)  # Profit Margin (%)
    roe = models.FloatField(null=True, blank=True)  # Return on Equity (%)
    debt_to_equity = models.FloatField(null=True, blank=True)  # Debt to Equity Ratio
    
    # Stock Price Range
    week_52_high = models.FloatField(null=True, blank=True)  # 52-week High
    week_52_low = models.FloatField(null=True, blank=True)  # 52-week Low
    day_high = models.FloatField(null=True, blank=True)  # Day High
    day_low = models.FloatField(null=True, blank=True)  # Day Low
    
    # Volume & Liquidity
    regular_market_volume = models.BigIntegerField(null=True, blank=True)  # Trading Volume
    average_volume = models.BigIntegerField(null=True, blank=True)  # Average Volume
    previous_close = models.FloatField(null=True, blank=True)  # Previous Close Price
    market_open = models.FloatField(null=True, blank=True)  # Market Open Price
    
    # Company Info
    industry = models.CharField(max_length=255, null=True, blank=True)
    sector = models.CharField(max_length=255, null=True, blank=True)
    employees = models.IntegerField(null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    business_summary = models.TextField(null=True, blank=True)
    long_name = models.CharField(max_length=255, null=True, blank=True)
    
    # Additional Financial Data
    total_revenue = models.CharField(max_length=100, null=True, blank=True)
    gross_profits = models.CharField(max_length=100, null=True, blank=True)
    book_value = models.FloatField(null=True, blank=True)
    
    # Timestamp
    last_updated = models.DateTimeField(auto_now=True)

    def _str_(self):
        return f"{self.name} ({self.code})"
    

class UserStock(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'stock')  # prevents duplicates

    def __str__(self):
        return f"{self.user.username} - {self.stock.code}"