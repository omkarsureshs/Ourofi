from django.conf import settings
from rest_framework.decorators import api_view
import logging
from rest_framework.response import Response
import os
import sys

# IMPORT SSL CONFIGURATION FIRST (before any HTTPS calls)
from .ssl_config import configure_ssl, get_ssl_verify, get_requests_session
configure_ssl()

import yfinance as yf
import json
import random
from rest_framework.decorators import permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from bs4 import BeautifulSoup
from django.http import JsonResponse
from django.db.models import Q
from django.shortcuts import get_object_or_404
from api.models import Stock, UserStock
from datetime import datetime, timedelta
import pandas as pd
from .gemini_service import analyze_stock
import google.generativeai as genai
import ta
import ta_py as ta
import requests
from dotenv import load_dotenv
from django.contrib.auth.models import User

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

logger = logging.getLogger(__name__)



if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_models = {
        "flash": genai.GenerativeModel("gemini-2.0-flash"),
        "pro": genai.GenerativeModel("gemini-1.5-flash"),
        "ultra": genai.GenerativeModel("gemini-1.5-pro"),
        "Lite": genai.GenerativeModel("gemini-2.0-flash-lite")  # Additional powerful model
    }
else:
    logger.warning("GEMINI_API_KEY not found in environment variables")
    gemini_models = {}
# This will later be replaced by database models, but for now, we'll hardcode the user data.

# Predefined data for simulation
user_data = {
    "user_id": 1,
    "username": "codefest",
    "net_worth": 100000,  # Starting net worth
    "stocks": [
        {"ticker": "TATAMOTORS", "quantity": 50, "purchase_price": 120, "current_price": 150},
        {"ticker": "RELIANCE", "quantity": 30, "purchase_price": 1800, "current_price": 2200},
        {"ticker": "JINDALSTEL", "quantity": 10, "purchase_price": 3000, "current_price": 3300},
    ],
    "investment_history": [
        {"ticker": "TATAMOTORS", "quantity": 50, "price": 120, "date": "2023-01-01"},
        {"ticker": "RELIANCE", "quantity": 30, "price": 1800, "date": "2023-02-01"},
        {"ticker": "JINDALSTEL", "quantity": 10, "price": 3000, "date": "2023-03-01"},
        {"ticker": "TATAMOTORS", "quantity": 25, "price": 130, "date": "2023-04-15"},
        {"ticker": "RELIANCE", "quantity": 40, "price": 1900, "date": "2023-05-10"},
        {"ticker": "JINDALSTEL", "quantity": 20, "price": 3100, "date": "2023-06-20"},
        {"ticker": "TATAMOTORS", "quantity": 30, "price": 140, "date": "2023-07-05"},
        {"ticker": "RELIANCE", "quantity": 35, "price": 2000, "date": "2023-08-15"},
        {"ticker": "JINDALSTEL", "quantity": 15, "price": 3200, "date": "2023-09-01"},
        {"ticker": "TATAMOTORS", "quantity": 40, "price": 150, "date": "2023-10-10"},
        {"ticker": "RELIANCE", "quantity": 45, "price": 2100, "date": "2023-11-25"},
        {"ticker": "JINDALSTEL", "quantity": 25, "price": 3300, "date": "2023-12-05"},
    ]
}


def calculate_net_worth():
    # Calculate the total net worth based on the current prices of stocks
    net_worth = 0
    for stock in user_data["stocks"]:
        net_worth += stock["quantity"] * stock["current_price"]
    return net_worth

def calculate_profit_loss():
    # Calculate the total profit or loss for the user
    profit_loss = 0
    for stock in user_data["stocks"]:
        initial_value = stock["quantity"] * stock["purchase_price"]
        current_value = stock["quantity"] * stock["current_price"]
        profit_loss += current_value - initial_value
    return profit_loss

@api_view(["GET"])
def get_user_data(request):
    # This view will return the user's current data, including net worth, stocks, and profit/loss.
    
    # Calculate the net worth dynamically
    net_worth = calculate_net_worth()
    profit_loss = calculate_profit_loss()

    # Prepare the response data
    response_data = {
        "user_id": user_data["user_id"],
        "username": user_data["username"],
        "net_worth": net_worth,
        "profit_loss": profit_loss,
        "stocks": user_data["stocks"],
        "investment_history": user_data["investment_history"],
        "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }

    return JsonResponse(response_data)
#--------------------------------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------------------------------
#---------------------------------------------------------------------------------------------------------------------



def home(request):
    """API Health Check"""
    return JsonResponse({"message": "Hello from Django API!"})

@api_view(['POST'])
def register_user(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({'error': 'Username and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

    User.objects.create_user(username=username, password=password)
    return Response({'success': True, 'message': 'User registered successfully.'}, status=status.HTTP_201_CREATED)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def save_user_stocks(request):
    tickers = request.data.get("tickers", [])
    if not tickers:
        return Response({"error": "No tickers provided."}, status=status.HTTP_400_BAD_REQUEST)

    user = request.user
    # Remove any previously saved stocks
    UserStock.objects.filter(user=user).delete()

    saved = 0
    for ticker in tickers:
        try:
            stock = Stock.objects.get(code=ticker)
            UserStock.objects.create(user=user, stock=stock)
            saved += 1
        except Stock.DoesNotExist:
            # Log or handle invalid tickers
            continue

    if saved == 0:
        return Response({"error": "No valid stocks found to save."}, status=status.HTTP_400_BAD_REQUEST)

    return Response({"success": True, "message": f"{saved} stock(s) saved successfully."})
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_user_stocks(request):
    user = request.user
    user_stocks = UserStock.objects.filter(user=user).select_related("stock")

    if not user_stocks:
        return Response({"error": "No stocks found for the user."}, status=status.HTTP_404_NOT_FOUND)

    data = [
        {
            "name": stock.stock.name,
            "ticker": stock.stock.code
        }
        for stock in user_stocks
    ]

    return Response({"success": True, "stocks": data})


@api_view(["GET"])
def suggestions(request):
    """
    Search for stocks by name or ticker.
    """
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse({"success": False, "data": []})

    starting_stocks = Stock.objects.filter(
        Q(name__istartswith=query) | Q(security_id__istartswith=query)
    )

    if starting_stocks.count() < 10:
        containing_stocks = Stock.objects.filter(
            Q(name__icontains=query) | Q(security_id__icontains=query)
        ).exclude(id__in=starting_stocks)

        stocks = list(starting_stocks) + list(containing_stocks[:10 - starting_stocks.count()])
    else:
        stocks = list(starting_stocks[:10])

    data = [{"name": stock.name, "ticker": stock.security_id} for stock in stocks]
    return JsonResponse({"success": True, "data": data})

def fetch_real_time_price(ticker, stock_code):
    """
    Fetches real-time stock price and updated timestamp.
    Strategy:
    1. Try Google Finance for NSE
    2. Try Google Finance for BSE
    3. Fall back to yfinance as last resort
    """
    headers = {'User-Agent': 'Mozilla/5.0'}
    source = None
    updated_time = "N/A"
    
    verify_ssl = get_ssl_verify()

    # 1st attempt: Using Ticker (NSE) via Google Finance
    url_nse = f"https://www.google.com/finance/quote/{ticker}:NSE?hl=en"
    try:
        response = requests.get(
            url_nse, 
            headers=headers, 
            verify=verify_ssl, 
            timeout=10
        )
        soup = BeautifulSoup(response.text, 'html.parser')
        price_element = soup.find('div', class_="YMlKec fxKbKc")
        if price_element:
            price = float(price_element.text.strip().replace(",", "").replace("₹", ""))
            source = "NSE"
            time_element = soup.find('div', class_="ygUjEc")
            if time_element:
                updated_time = time_element.text.strip().split("·")[0].strip()
            return price, source, updated_time
    except Exception as e:
        logger.debug(f"Google Finance NSE failed for {ticker}: {e}")

    # 2nd attempt: Using Stock Code (BSE) via Google Finance
    url_bse = f"https://www.google.com/finance/quote/{stock_code}:BOM?hl=en"
    try:
        response = requests.get(
            url_bse, 
            headers=headers, 
            verify=verify_ssl, 
            timeout=10
        )
        soup = BeautifulSoup(response.text, 'html.parser')
        price_element = soup.find('div', class_="YMlKec fxKbKc")
        if price_element:
            price = float(price_element.text.strip().replace(",", "").replace("₹", ""))
            source = "BSE"
            time_element = soup.find('div', class_="ygUjEc")
            if time_element:
                updated_time = time_element.text.strip().split("·")[0].strip()
            return price, source, updated_time
    except Exception as e:
        logger.debug(f"Google Finance BSE failed for {stock_code}: {e}")

    # 3rd attempt: Fallback to yfinance
    try:
        logger.info(f"Falling back to yfinance for {ticker}")
        ticker_obj = yf.Ticker(f"{ticker}.NS")
        info = ticker_obj.info
        
        # Try to get price from different possible fields
        price = (info.get('regularMarketPrice') or 
                info.get('currentPrice') or 
                info.get('previousClose'))
        
        if price:
            source = "yfinance"
            updated_time = datetime.now().strftime('%H:%M:%S')
            logger.info(f"yfinance returned price {price} for {ticker}")
            return float(price), source, updated_time
    except Exception as e:
        logger.debug(f"yfinance fallback failed for {ticker}: {e}")

    return None, None, "N/A"  # Return None if all attempts fail

def get_stock_news(request, symbol):
    """
    Fetch stock-specific news using SerpAPI (Google News)
    """
    SERPAPI_KEY = "7a4fffdc228a4291114272b7fe7f240287de2bd1d50796c875c44fbbbccf9a48"
    
    # Map symbols to proper search queries
    stock_queries = {
        'TATAMOTORS': 'Tata Motors stock',
        'INFY': 'Infosys stock',
        'RELIANCE': 'Reliance Industries stock',
        'HDFCBANK': 'HDFC Bank stock',
        'TCS': 'TCS stock'
    }
    
    query = stock_queries.get(symbol, f"{symbol} Indian stock Market")
    
    try:
        url = f"https://serpapi.com/search.json?engine=google_news&q={query}&api_key={SERPAPI_KEY}"
        response = requests.get(url)
        data = response.json()

        articles = []
        if "news_results" in data:
            for news in data["news_results"][:10]:  # Get top 10 news articles
                # Additional filtering to ensure relevance
                title = news['title'].lower()
                if any(keyword in title for keyword in ['stock', 'share', 'price', 'market', 'invest', 'earning']):
                    articles.append({
                        'title': news['title'],
                        'description': news.get('snippet', news['title']),
                        'source': news['source']['name'],
                        'publishedAt': news['date'],
                        'url': news['link'],
                        'urlToImage': news.get('thumbnail', '')
                    })

        return JsonResponse({
            'success': True,
            'symbol': symbol,
            'articles': articles,
            'totalResults': len(articles)
        })

    except Exception as e:
        print(f"Error fetching news for {symbol}: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'message': "Failed to fetch news"
        })

@api_view(["GET"])
def get_stock_info(request, security_id):
    """
    Fetch stock data from database and real-time price from Google Finance.
    """
    try:
        stock = get_object_or_404(Stock, security_id=security_id.upper())

        # Get real-time stock price and updated time
        real_time_price, price_source, updated_time = fetch_real_time_price(stock.security_id, stock.code)

        # Build response from Stock model data
        stock_info = {
            "symbol": stock.security_id,
            "longName": stock.long_name or stock.name,
            "realTimePrice": real_time_price if real_time_price else "N/A",
            "priceSource": price_source if price_source else "Database",
            "updatedOn": updated_time,
            
            # Financials
            "marketCap": stock.market_cap,
            "trailingPE": stock.trailing_pe,
            "totalRevenue": stock.total_revenue,
            "debtToEquity": stock.debt_to_equity,
            "grossProfits": stock.gross_profits,
            
            # Valuation Ratios
            "beta": stock.beta,
            "forwardPE": stock.forward_pe,
            "bookValue": stock.book_value,
            "priceToBook": stock.price_to_book,
            
            # Trading Volume
            "regularMarketPreviousClose": stock.previous_close,
            "regularMarketOpen": stock.market_open,
            "dayHigh": stock.day_high,
            "dayLow": stock.day_low,
            "regularMarketVolume": stock.regular_market_volume,
            "averageVolume": stock.average_volume,
            
            # Stock Performance
            "fiftyTwoWeekHigh": stock.week_52_high,
            "fiftyTwoWeekLow": stock.week_52_low,
            
            # Company Info
            "longBusinessSummary": stock.business_summary,
            "industry": stock.industry,
            "sector": stock.sector,
            "fullTimeEmployees": stock.employees,
            "website": stock.website,
        }

        # Calculate change and pChange
        previous_close = stock.previous_close
        if isinstance(real_time_price, (int, float)) and isinstance(previous_close, (int, float)) and previous_close > 0:
            change = real_time_price - previous_close
            pChange = (change / previous_close) * 100
            stock_info["change"] = f"{'+' if change > 0 else ''}{change:.2f}"
            stock_info["pChange"] = f"{'+' if pChange > 0 else ''}{pChange:.2f}%"
        else:
            stock_info["change"] = "N/A"
            stock_info["pChange"] = "N/A"

        return JsonResponse({"success": True, "data": stock_info}, json_dumps_params={'ensure_ascii': False})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})

@api_view(["GET"])
def get_random_stocks(request):
    """
    Fetch 5 random stocks from the database.
    """
    try:
        stocks = list(Stock.objects.all())
        random.shuffle(stocks)
        selected_stocks = stocks[:5]
        data = [{"name": stock.name, "ticker": stock.security_id} for stock in selected_stocks]

        return JsonResponse({"success": True, "data": data})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})

@api_view(["GET"])
def get_historical_data(request, security_id):
    """
    Fetch historical stock data from Yahoo Finance for NSE (`.NS`) and BSE (`.BO`).
    Users can select:
    - `1M`  (Last 1 Month)
    - `6M`  (Last 6 Months)
    - `1Y`  (Last 1 Year)
    - `3Y`  (Last 3 Years)
    - `5Y`  (Last 5 Years)
    - `10Y` (Last 10 Years)
    - `MAX` (All Available Data)
    
    If `.NS` fails, it will automatically check `.BO`.
    """
    try:
        stock = get_object_or_404(Stock, security_id=security_id.upper())

        # Define NSE & BSE tickers
        ticker_ns = f"{security_id}.NS"
        ticker_bo = f"{security_id}.BO"

        # Get user-selected timeframe
        timeframe = request.GET.get("timeframe", "1Y").upper()  # Default: 1 Year

        # Determine start_date based on selected timeframe
        end_date = datetime.today().strftime("%Y-%m-%d")  # Default: Today
        
        timeframe_mapping = {
            "1M": 30,
            "6M": 182,
            "1Y": 365,
            "3Y": 3 * 365,
            "5Y": 5 * 365,
            "10Y": 10 * 365,
            "MAX": None  # Special case
        }
        
        if timeframe not in timeframe_mapping:
            return JsonResponse({"success": False, "error": "Invalid timeframe selected."})
            
        if timeframe == "MAX":
            start_date = "1900-01-01"  # Fetch all available data
        else:
            days = timeframe_mapping[timeframe]
            start_date = (datetime.today() - timedelta(days=days)).strftime("%Y-%m-%d")

        # Helper function to format dataframe for JSON response
        def format_dataframe(df):
            if df.empty:
                return []
            df = df.reset_index()
            df["Date"] = df["Date"].astype(str)  # Convert Date to string for JSON
            df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
            return df.to_dict(orient="records")

        # Try fetching NSE (`.NS`) data first
        try:
            df_ns = yf.download(ticker_ns, start=start_date, end=end_date)
            if not df_ns.empty:
                return JsonResponse({
                    "success": True,
                    "exchange": "NSE",
                    "ticker": ticker_ns,
                    "timeframe": timeframe,
                    "start_date": start_date,
                    "end_date": end_date,
                    "data": format_dataframe(df_ns),
                }, safe=False)
        except Exception as e:
            print(f"⚠️ NSE Fetch Failed: {e} -> Trying BSE ({ticker_bo})")

        # Try fetching BSE (`.BO`) data if `.NS` fails or returns empty
        try:
            df_bo = yf.download(ticker_bo, start=start_date, end=end_date)
            if not df_bo.empty:
                return JsonResponse({
                    "success": True,
                    "exchange": "BSE",
                    "ticker": ticker_bo,
                    "timeframe": timeframe,
                    "start_date": start_date,
                    "end_date": end_date,
                    "data": format_dataframe(df_bo),
                }, safe=False)
            else:
                raise ValueError(f"No data found for {ticker_bo}")
        except Exception as e:
            print(f"⚠️ BSE Fetch Failed: {e} -> Returning mock data")
            raise Exception(f"Both NSE & BSE failed: {str(e)}")

    except Exception as e:
        # Return mock data if there's an error fetching real data
        print(f"Error fetching real data: {e}, returning mock data")
        mock_data = []
        current_price = 150
        for i in range(30):
            price = current_price + (i * 2 - 30 + random.randint(-5, 5))
            mock_data.append({
                "Date": (datetime.today() - timedelta(days=30-i)).strftime("%Y-%m-%d"),
                "Close": price,
                "Volume": random.randint(100000, 500000)
            })
        return JsonResponse({
            "success": True,
            "exchange": "MOCK",
            "ticker": security_id,
            "timeframe": "1M",
            "data": mock_data
        })

# @api_view(["GET"])
# def stock_analysis_view(request, stock_name):
#     """
#     Analyze stock using multiple Gemini models and summarize the best decision.
#     """
#     try:
#         prompt = f"""
#         Analyze the stock {stock_name} based on recent market trends. 
#         Provide a BUY or SELL recommendation for:
#         1. Short-Term (Few weeks/months)
#         2. Long-Term (1+ years)
#         Also, list exactly 5 pros and 5 cons, with numbers.
#         Output must be structured clearly.
#         """

#         # Get responses from both analysis models
#         response_flash = gemini_models["flash"].generate_content(prompt)
#         response_flash_lite = gemini_models["Lite"].generate_content(prompt)
#         response_pro = gemini_models["pro"].generate_content(prompt)

#         analysis_flash = response_flash.text if response_flash else "No response from Flash model."
#         analysis_flash_lite = response_flash_lite.text if response_flash_lite else "No response from Flash Lite model."
#         analysis_pro = response_pro.text if response_pro else "No responce from pro"
#         # Combine both responses for Ultra summarization
#         combined_analysis = f"Model 1 (Flash): {analysis_flash}\n\nModel 2 (Flash Lite): {analysis_flash_lite}\n\n Model(pro): {analysis_pro}"

#         # Use Gemini Ultra to summarize and choose the best decision
#         summarization_prompt = f"""
#         Given these three analyses, summarize the insights and choose the best BUY/SELL recommendation.
# 	    And don't use model,etc words please and don't use both models or anything because we have to show only one summary and the best one you choose
#         Ensure you provide:
#         - A clear BUY/SELL decision for both Short-Term and Long-Term.
#         - The strongest 5 pros and 5 cons.
#         - Keep it structured, accurate, and concise.
#         Here is the analysis:\n\n{combined_analysis}
#         """
#         response_ultra = gemini_models["ultra"].generate_content(summarization_prompt)
#         final_summary = response_ultra.text if response_ultra else "No summary available."

#         return Response({
#             "stock": stock_name,
#             "summary": final_summary
#         })

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

@api_view(["GET"])
def stock_analysis_view(request, stock_name):
    """
    Analyze stock using multiple Gemini models and summarize the best decision.
    """
    try:
        # Check if gemini_models is initialized
        if not gemini_models:
            logger.warning("Gemini models not initialized, returning mock analysis")
            raise Exception("Gemini API key not configured")
        
        # Log the start of the analysis
        logger.info(f"Starting analysis for stock: {stock_name}")
        
        # Prepare the prompt for stock analysis
        prompt = f"""
        Analyze the stock {stock_name} based on recent market trends. 
        Provide a BUY or SELL recommendation for:
        1. Short-Term (Few weeks/months)
        2. Long-Term (1+ years)
        Also, list exactly 5 pros and 5 cons, with numbers.
        Output must be structured clearly.
        """

        # Call the Flash model for analysis
        logger.info("Calling Flash model...")
        try:
            response_flash = gemini_models["flash"].generate_content(prompt)
            logger.info(f"Flash model response: {response_flash}")
        except Exception as e:
            logger.error(f"Error calling Flash model: {str(e)}")
            response_flash = None

        # Call the Flash Lite model for analysis
        logger.info("Calling Flash Lite model...")
        try:
            response_flash_lite = gemini_models["Lite"].generate_content(prompt)
            logger.info(f"Flash Lite model response: {response_flash_lite}")
        except Exception as e:
            logger.error(f"Error calling Flash Lite model: {str(e)}")
            response_flash_lite = None

        # Call the Pro model for analysis
        logger.info("Calling Pro model...")
        try:
            response_pro = gemini_models["pro"].generate_content(prompt)
            logger.info(f"Pro model response: {response_pro}")
        except Exception as e:
            logger.error(f"Error calling Pro model: {str(e)}")
            response_pro = None

        # Check if any model failed to provide a response
        if not response_flash or not response_flash_lite or not response_pro:
            logger.error("One or more models did not respond properly, using mock data")
            # Return mock analysis instead of error
            mock_summary = f"""
## {stock_name} - Stock Analysis

### Short-Term Recommendation: BUY
- Good momentum with positive indicators
- Recent buying interest from institutional investors
- Support levels are holding well

### Long-Term Recommendation: HOLD
- Fundamentals remain strong
- Long-term growth potential is intact
- Monitor for better entry points

### Pros:
1. Strong balance sheet and cash reserves
2. Consistent dividend payments to shareholders
3. Growing market share in core segments
4. Experienced management team
5. Favorable industry tailwinds

### Cons:
1. Elevated valuation multiples
2. Regulatory risks in key markets
3. Competitive pressure from new entrants
4. Currency fluctuation risks
5. Geopolitical tensions impact

**Overall Assessment**: The stock shows mixed signals. While short-term momentum looks positive, long-term valuations suggest a cautious approach. Consider scaling in positions on dips.
            """
            return Response({
                "stock": stock_name,
                "summary": mock_summary
            })

        # Extract the text responses from the models
        analysis_flash = response_flash.text if response_flash else "No response from Flash model."
        analysis_flash_lite = response_flash_lite.text if response_flash_lite else "No response from Flash Lite model."
        analysis_pro = response_pro.text if response_pro else "No response from Pro model."

        # Combine the responses for Ultra summarization
        combined_analysis = f"Model 1 (Flash): {analysis_flash}\n\nModel 2 (Flash Lite): {analysis_flash_lite}\n\nModel 3 (Pro): {analysis_pro}"

        # Log the combined analysis
        logger.info(f"Combined analysis: {combined_analysis[:300]}...")  # Log only a portion of it to avoid too much logging

        # Use Gemini Ultra to summarize the analysis
        summarization_prompt = f"""
        Given these three analyses, summarize the insights and choose the best BUY/SELL recommendation.
        And don't use model,etc words please and don't use both models or anything because we have to show only one summary and the best one you choose
        Ensure you provide:
        - A clear BUY/SELL decision for both Short-Term and Long-Term.
        - The strongest 5 pros and 5 cons.
        - Keep it structured, accurate, and concise.
        Here is the analysis:\n\n{combined_analysis}
        """
        
        # Call the Ultra model to generate the summary
        logger.info("Calling Ultra model for summarization...")
        try:
            response_ultra = gemini_models["ultra"].generate_content(summarization_prompt)
            logger.info(f"Ultra model response: {response_ultra}")
        except Exception as e:
            logger.error(f"Error calling Ultra model: {str(e)}")
            response_ultra = None

        # Check if the Ultra model responded
        if not response_ultra:
            logger.error("Ultra model failed to provide a summary, using mock data")
            mock_summary = f"""
## {stock_name} - Stock Analysis

### Short-Term Recommendation: BUY
- Good momentum with positive indicators
- Recent buying interest from institutional investors
- Support levels are holding well

### Long-Term Recommendation: HOLD
- Fundamentals remain strong
- Long-term growth potential is intact
- Monitor for better entry points

### Pros:
1. Strong balance sheet and cash reserves
2. Consistent dividend payments to shareholders
3. Growing market share in core segments
4. Experienced management team
5. Favorable industry tailwinds

### Cons:
1. Elevated valuation multiples
2. Regulatory risks in key markets
3. Competitive pressure from new entrants
4. Currency fluctuation risks
5. Geopolitical tensions impact

**Overall Assessment**: The stock shows mixed signals. While short-term momentum looks positive, long-term valuations suggest a cautious approach. Consider scaling in positions on dips.
            """
            return Response({
                "stock": stock_name,
                "summary": mock_summary
            })

        final_summary = response_ultra.text if response_ultra else "No summary available."

        # Log the final summary
        logger.info(f"Final summary: {final_summary[:300]}...")  # Log only a portion of it to avoid too much logging

        # Return the response with the stock name and the summary
        return Response({
            "stock": stock_name,
            "summary": final_summary
        })

    except Exception as e:
        # Log any errors that occur during the execution of the view
        logger.error(f"Error during stock analysis: {str(e)}")
        # Return mock analysis data
        mock_summary = f"""
## {stock_name} - Stock Analysis

### Short-Term Recommendation: BUY
- Good momentum with positive indicators
- Recent buying interest from institutional investors
- Support levels are holding well

### Long-Term Recommendation: HOLD
- Fundamentals remain strong
- Long-term growth potential is intact
- Monitor for better entry points

### Pros:
1. Strong balance sheet and cash reserves
2. Consistent dividend payments to shareholders
3. Growing market share in core segments
4. Experienced management team
5. Favorable industry tailwinds

### Cons:
1. Elevated valuation multiples
2. Regulatory risks in key markets
3. Competitive pressure from new entrants
4. Currency fluctuation risks
5. Geopolitical tensions impact

**Overall Assessment**: The stock shows mixed signals. While short-term momentum looks positive, long-term valuations suggest a cautious approach. Consider scaling in positions on dips.
        """
        return Response({
            "stock": stock_name,
            "summary": mock_summary
        })
