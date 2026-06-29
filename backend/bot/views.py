from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import BotTradeLog
import requests
import os
import logging

logger = logging.getLogger(__name__)

@api_view(["GET"])
def analyze_and_trade(request, stock_name):
    """
    Analyze stock and simulate trading decision without actual execution.
    For production, integrate with Zerodha KiteConnect properly.
    """
    try:
        # Fetch AI analysis for the stock
        analysis_url = f"http://127.0.0.1:8000/api/analyze/{stock_name}/"
        analysis_response = requests.get(analysis_url)
        analysis_data = analysis_response.json()
        summary = analysis_data.get("summary", "").lower()

        # Determine trading action based on AI analysis
        if "buy" in summary:
            action = "BUY"
            confidence = 0.75
        elif "sell" in summary:
            action = "SELL"
            confidence = 0.65
        else:
            action = "HOLD"
            confidence = 0.50

        # Simulate order execution (no actual trading)
        order_id = None
        message = "Trade simulated - No actual execution (Demo Mode)"

        if action != "HOLD":
            # Generate mock order ID for demo
            import random
            order_id = f"SIM_{stock_name}_{random.randint(100000, 999999)}"
            message = f"{action} order simulated! (Quantity: 1, Type: MARKET)"

        # Save bot activity to database
        try:
            BotTradeLog.objects.create(
                stock=stock_name,
                action=action,
                order_id=order_id,
                summary=summary[:500],  # Limit to 500 chars
                status="Simulated" if action != "HOLD" else "No Action"
            )
        except Exception as db_error:
            logger.warning(f"Could not save bot log: {str(db_error)}")

        return Response({
            "stock": stock_name,
            "decision": action,
            "confidence": confidence,
            "order_id": order_id,
            "message": message,
            "analysis_summary": summary[:200]
        })

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching analysis: {str(e)}")
        return Response({"error": f"Could not fetch stock analysis: {str(e)}"}, status=500)
    except Exception as e:
        logger.error(f"Error in analyze_and_trade: {str(e)}")
        return Response({"error": str(e)}, status=500)


@api_view(["GET"])
def get_bot_logs(request):
    """
    Retrieve all bot trading logs
    """
    try:
        logs = BotTradeLog.objects.all().order_by("-timestamp")
        data = [
            {
                "stock": log.stock,
                "action": log.action,
                "order_id": log.order_id,
                "summary": log.summary,
                "status": log.status,
                "timestamp": log.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            }
            for log in logs
        ]
        return Response(data)
    except Exception as e:
        logger.error(f"Error fetching bot logs: {str(e)}")
        return Response({"error": str(e)}, status=500)
