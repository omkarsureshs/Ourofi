from django.db import models

class BotTradeLog(models.Model):
    stock = models.CharField(max_length=20)
    action = models.CharField(max_length=10)  # BUY / SELL / HOLD
    order_id = models.CharField(max_length=100, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    summary = models.TextField()
    status = models.CharField(max_length=50, default="Executed")

    def __str__(self):
        return f"{self.stock} - {self.action} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
