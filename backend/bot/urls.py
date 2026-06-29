from django.urls import path
from .views import analyze_and_trade, get_bot_logs


urlpatterns = [
    path("auto-trade/<str:stock_name>/", analyze_and_trade, name="analyze_and_trade"),
    path("get-bot-logs/", get_bot_logs, name="get_bot_logs"),
]
