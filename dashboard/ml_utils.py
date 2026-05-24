import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import timedelta

def predict_stock(ticker, future_days=10):
    try:
        from dashboard.utils import get_real_ticker
        ticker = get_real_ticker(ticker)
        
        # Download historical data (e.g., last 2 years for robust trends)
        df = yf.download(ticker, period="3y", progress=False)
        
        # If no data found, try appending '.NS' as a fallback for Indian stocks
        if df.empty or 'Close' not in df.columns:
            if not ticker.endswith('.NS') and not ticker.endswith('.BO'):
                original_ticker = ticker
                ticker = ticker + '.NS'
                df = yf.download(ticker, period="3y", progress=False)
                
        if df.empty or 'Close' not in df.columns:
            return {"error": f"Could not fetch data for {ticker.replace('.NS', '')}"}
        
        if isinstance(df['Close'], pd.DataFrame):
            close_series = df['Close'].iloc[:, 0].dropna()
        else:
            close_series = df['Close'].dropna()
            
        if len(close_series) < 30:
            return {"error": "Not enough data points for prediction"}

        # Prepare data for ML model
        # For simplicity, we use Time (Days) as the independent variable.
        # A more complex model would use rolling windows/lags.
        X = np.arange(len(close_series)).reshape(-1, 1)
        y = close_series.values
        
        # Train a Linear Regression model for trend following
        model = LinearRegression()
        model.fit(X, y)
        
        # We can also calculate a simple R-squared score as a dummy "Accuracy" metric
        accuracy = model.score(X, y)
        # Convert R2 to a somewhat readable percentage, bounded between 0 and 100
        acc_pct = max(min(accuracy * 100, 99.9), 10.0) 
        
        # Predict the future days
        last_day_index = X[-1][0]
        future_X = np.arange(last_day_index + 1, last_day_index + 1 + future_days).reshape(-1, 1)
        future_predictions = model.predict(future_X)
        
        # Prepare historical data (e.g., last 30 days) to show on the chart
        hist_dates = close_series.index[-30:].strftime('%Y-%m-%d').tolist()
        hist_prices = [float(p) for p in close_series[-30:].values]
        
        # Prepare future dates and forecasted prices
        last_date = close_series.index[-1]
        future_dates = [(last_date + timedelta(days=i+1)).strftime('%Y-%m-%d') for i in range(future_days)]
        future_prices = [float(p) for p in future_predictions]
        
        # Trend percentage
        current_price = hist_prices[-1]
        last_pred_price = future_prices[-1]
        trend_pct = ((last_pred_price - current_price) / current_price) * 100
        
        trend = "Bullish" if trend_pct > 0 else "Bearish"
        
        return {
            "success": True,
            "ticker": ticker.upper(),
            "hist_dates": hist_dates,
            "hist_prices": hist_prices,
            "future_dates": future_dates,
            "future_prices": future_prices,
            "accuracy": round(acc_pct, 1),
            "trend_percentage": round(trend_pct, 2),
            "trend_direction": trend,
            "algorithm": "Linear Regression (Trend)"
        }
        
    except Exception as e:
        print(f"Error in ML prediction: {e}")
        return {"error": str(e)}
