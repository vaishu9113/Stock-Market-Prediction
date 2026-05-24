from django.db import models

class Stock(models.Model):
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    current_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    market_cap = models.CharField(max_length=50, blank=True, null=True)
    pe_ratio = models.FloatField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.symbol} - {self.name}"

class Portfolio(models.Model):
    user_name = models.CharField(max_length=50, default="Guest")
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    shares = models.IntegerField(default=1)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_name} - {self.stock.symbol} ({self.shares})"

class News(models.Model):
    title = models.CharField(max_length=255)
    summary = models.TextField()
    source = models.CharField(max_length=100)
    sentiment_score = models.FloatField(default=0.0)  # Range -1 to 1 (-1: Negative, 1: Positive)
    published_at = models.DateTimeField(auto_now_add=True)
    related_stock = models.ForeignKey(Stock, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name_plural = "News"
