from django.urls import path
from .views import (
    home, suggestions, get_stock_info, 
    get_random_stocks, get_historical_data, 
    get_stock_news, stock_analysis_view, save_user_stocks,
    register_user, get_user_stocks, get_user_data
)

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('', home, name='home'),
    path('suggestions/', suggestions, name='suggestions'),
    path('stock/<str:security_id>/', get_stock_info, name='get_stock_info'),
    path('news/<str:symbol>/', get_stock_news, name='get_stock_news'),
    path('random-stocks/', get_random_stocks, name='get_random_stocks'),
    path("stock/<str:security_id>/history/", get_historical_data, name="get_historical_data"),
    path('analyze/<str:stock_name>/', stock_analysis_view, name='stock_analysis'),  
    path("save-user-stocks/", save_user_stocks, name='save_user_stocks'),
    path("user-stocks/", get_user_stocks, name="get_user_stocks"),

    # 🧠 Bot trading simulation
    path("user-data/", get_user_data, name="get_user_data"),

    # 🔐 Auth routes
    path('register/', register_user, name='register'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
