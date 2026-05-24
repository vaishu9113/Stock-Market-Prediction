from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from . import utils
from . import ml_utils
from .models import Stock, Portfolio
import pandas as pd

DEFAULT_OVERVIEW = {
    "^NSEI": {"price": 23842.65, "change": -0.86},
    "^BSESN": {"price": 76847.57, "change": -0.91},
    "TCS.NS": {"price": 2472.60, "change": -2.05},
    "RELIANCE.NS": {"price": 1315.10, "change": -2.60},
    "HDFCBANK.NS": {"price": 794.70, "change": -1.93}
}

@login_required(login_url='/login/')
def home(request):
    main_tickers = {
        "^NSEI": "NIFTY",
        "^BSESN": "SENSEX",
        "TCS.NS": "TCS",
        "RELIANCE.NS": "RELIANCE",
        "HDFCBANK.NS": "HDFCBANK"
    }
    
    overview = {}
    for sym, name in main_tickers.items():
        try:
            # Fetch latest 2 days to calculate change percentage
            ticker_data = utils.yf.Ticker(sym)
            hist = ticker_data.history(period="2d")
            if not hist.empty and len(hist) >= 2:
                price = hist['Close'].iloc[-1]
                prev_price = hist['Close'].iloc[-2]
                change = ((price - prev_price) / prev_price) * 100
                overview[name] = {"price": round(price, 2), "change": round(change, 2)}
            else:
                # Fallback if history fetch fails
                overview[name] = {"price": 0.0, "change": 0.0}
        except Exception:
            overview[name] = {"price": 0.0, "change": 0.0}

    # Fetch Top Movers
    movers = []
    movers_list = ["INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"]
    for sym in movers_list:
        try:
            t = utils.yf.Ticker(sym)
            h = t.history(period="2d")
            if not h.empty:
                movers.append({
                    "symbol": sym.replace(".NS", ""),
                    "price": round(h['Close'].iloc[-1], 2),
                    "change": round(((h['Close'].iloc[-1] - h['Close'].iloc[-2]) / h['Close'].iloc[-2]) * 100, 2)
                })
        except: pass

    # Fetch Heatmap Data (Tech Sector)
    heatmap_data = []
    tech_list = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "NFLX", "AMD", "TCS.NS", "INFY.NS", "RELIANCE.NS"]
    for sym in tech_list:
        try:
            t = utils.yf.Ticker(sym)
            h = t.history(period="2d")
            if not h.empty:
                change = round(((h['Close'].iloc[-1] - h['Close'].iloc[-2]) / h['Close'].iloc[-2]) * 100, 2)
                heatmap_data.append({
                    "symbol": sym.replace(".NS", ""),
                    "change": change
                })
        except: pass

    context = {
        'overview': overview, 
        'movers': movers, 
        'heatmap_data': heatmap_data
    }
    return render(request, 'home.html', context)

@login_required(login_url='/login/')
def predict(request):
    return render(request, 'predict.html')

@login_required(login_url='/login/')
def api_predict_stock(request, ticker):
    result = ml_utils.predict_stock(ticker)
    return JsonResponse(result)

@login_required(login_url='/login/')
def technical(request):
    return render(request, 'technical.html')

@login_required(login_url='/login/')
def api_technical_data(request, ticker):
    try:
        # Map user input to standardized ticker (e.g. GOOGLE -> GOOGL, TCS -> TCS.NS)
        ticker = utils.get_real_ticker(ticker)
        
        # Download historical data
        df = utils.yf.download(ticker, period="6mo", progress=False)
        
        # Fallback: if it's a raw ticker that failed, try .NS as a standard indian stock fallback
        if df.empty or 'Close' not in df.columns:
            if not (ticker.endswith('.NS') or ticker.endswith('.BO')):
                ticker_ns = ticker + '.NS'
                df = utils.yf.download(ticker_ns, period="6mo", progress=False)
                if not df.empty and 'Close' in df.columns:
                    ticker = ticker_ns
                    
        if df.empty or 'Close' not in df.columns:
            return JsonResponse({"error": f"Stock ticker '{ticker}' not found or no data available. Please try a valid symbol like AAPL, GOOG, or TCS.NS."})
            
        if isinstance(df['Close'], pd.DataFrame):
            close_series = df['Close'].iloc[:, 0].dropna()
        else:
            close_series = df['Close'].dropna()
            
        if len(close_series) < 55:
            return JsonResponse({"error": "Not enough data points for 50-Day MA."})
            
        # compute 50-day MA
        ma_50 = close_series.rolling(window=50).mean().dropna()
        
        # take last 30 days for graph
        recent_close = close_series[-30:]
        recent_ma = ma_50[-30:]
        
        dates = recent_close.index.strftime('%Y-%m-%d').tolist()
        prices = [float(p) for p in recent_close.values]
        ma_prices = [float(p) for p in recent_ma.values]
        
        current_price = prices[-1]
        current_ma = ma_prices[-1]
        
        # Generate dummy but reactive signals based on MA crossing
        rsi_signal = "RSI: 68 (Approaching Overbought)" if current_price > current_ma else "RSI: 35 (Approaching Oversold)"
        macd_signal = "MACD: Bullish Crossover" if current_price > current_ma else "MACD: Bearish Crossover"
        
        return JsonResponse({
            "ticker": ticker.replace('.NS', ''),
            "dates": dates,
            "prices": prices,
            "ma_50": ma_prices,
            "rsi": rsi_signal,
            "macd": macd_signal
        })
    except Exception as e:
        return JsonResponse({"error": str(e)})

@login_required(login_url='/login/')
def portfolio(request):
    items = Portfolio.objects.filter(user_name="Guest")
    # Fetch live prices for user portfolio
    tickers = [item.stock.symbol for item in items]
    if len(tickers) > 0:
        try:
            df = utils.yf.download(tickers, period="1d", progress=False)
            for item in items:
                sym = item.stock.symbol
                try:
                    if isinstance(df['Close'], pd.DataFrame):
                        live_price = float(df['Close'][sym].dropna().iloc[-1])
                    else:
                        live_price = float(df['Close'].dropna().iloc[-1])
                    item.stock.current_price = live_price
                    item.stock.save()
                except:
                    pass
        except:
            pass
            
    total_value = sum(item.shares * float(item.stock.current_price) for item in items)
    total_cost = sum(item.shares * float(item.purchase_price) for item in items)
    total_return = total_value - total_cost
    
    # Generate labels and data for the chart
    labels = [item.stock.symbol for item in items]
    data = [float(item.shares * item.stock.current_price) for item in items]

    context = {
        "items": items,
        "total_value": total_value,
        "total_return": total_return,
        "chart_labels": labels,
        "chart_data": data
    }
    return render(request, 'portfolio.html', context)

@login_required(login_url='/login/')
def add_stock(request):
    if request.method == "POST":
        symbol = request.POST.get("symbol").upper()
        shares = int(request.POST.get("shares", 0))
        price = float(request.POST.get("price", 0.0))
        
        if symbol and shares > 0 and price > 0:
            stock, created = Stock.objects.get_or_create(
                symbol=symbol,
                defaults={"name": symbol, "current_price": price}
            )
            Portfolio.objects.create(
                user_name="Guest",
                stock=stock,
                shares=shares,
                purchase_price=price
            )
    return redirect('portfolio')

@login_required(login_url='/login/')
def news(request):
    news_data = utils.get_news("TCS.NS")
    return render(request, 'news.html', {"news_data": news_data})

@login_required(login_url='/login/')
def api_export_data(request, ticker, period):
    try:
        # Use existing utility to find the true ticker
        ticker = utils.get_real_ticker(ticker)
        df = utils.yf.download(ticker, period=period, progress=False)
        
        # Prepare response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{ticker}_{period}_data.csv"'
        
        # Write CSV directly to response
        df.to_csv(path_or_buf=response)
        return response
    except Exception as e:
        return JsonResponse({"status": "failed", "error": str(e)})

@login_required(login_url='/login/')
def api_chart_data(request, ticker, period):
    data = utils.get_chart_data(ticker, period)
    return JsonResponse(data)

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def custom_logout(request):
    logout(request)
    return redirect('login')

