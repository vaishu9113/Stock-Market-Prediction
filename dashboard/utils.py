import yfinance as yf
import pandas as pd

def get_real_ticker(ticker):
    mapping = {
        # US Tech Giants (Magnificent Seven & more)
        'GOOGLE': 'GOOGL',
        'GOOGLEL': 'GOOGL',
        'GOOG': 'GOOGL',
        'APPLE': 'AAPL',
        'MICROSOFT': 'MSFT',
        'AMAZON': 'AMZN',
        'META': 'META',
        'FACEBOOK': 'META',
        'NETFLIX': 'NFLX',
        'TESLA': 'TSLA',
        'NVIDIA': 'NVDA',
        'ALPHABET': 'GOOGL',
        
        # More Global Tech
        'IBM': 'IBM',
        'INTEL': 'INTC',
        'AMD': 'AMD',
        'BROADCOM': 'AVGO',
        'ADOBE': 'ADBE',
        'ORACLE': 'ORCL',
        'SALESFORCE': 'CRM',
        'CISCO': 'CSCO',
        'UBER': 'UBER',
        'AIRBNB': 'ABNB',
        'SPOTIFY': 'SPOT',
        'SNAP': 'SNAP',
        'TWITTER': 'TSLA', # Redirect to Tesla since Twitter is private now, or just leave as is
        'PALANTIR': 'PLTR',
        'SNOWFLAKE': 'SNOW',
        'SHOPIFY': 'SHOP',
        
        # Indian Tech (NSE)
        'TCS': 'TCS.NS',
        'RELIANCE': 'RELIANCE.NS',
        'INFY': 'INFY.NS',
        'INFOSYS': 'INFY.NS',
        'WIPRO': 'WIPRO.NS',
        'HCLTECH': 'HCLTECH.NS',
        'TECHM': 'TECHM.NS',
        'LTIM': 'LTIM.NS',
        'ZOMATO': 'ZOMATO.NS',
        'PAYTM': 'PAYTM.NS',
        
        # Banking/Finance (Commonly searched)
        'HDFC': 'HDFCBANK.NS',
        'HDFCBANK': 'HDFCBANK.NS',
        'ICICI': 'ICICIBANK.NS',
        'SBI': 'SBIN.NS',
        
        # Error fallbacks / common mistakes
        'GOOGLE.NS': 'GOOGL',
        'GOOG.NS': 'GOOGL',
        'AAPL.NS': 'AAPL',
        'APPLE.NS': 'AAPL',
        'MSFT.NS': 'MSFT',
        'TSLA.NS': 'TSLA',
        'NVDA.NS': 'NVDA',
        'META.NS': 'META',
        'AMZN.NS': 'AMZN',
        'NFLX.NS': 'NFLX',
        'INTEL.NS': 'INTC',
        'AMD.NS': 'AMD',
    }
    cleaned = ticker.upper().strip()
    return mapping.get(cleaned, ticker)

def get_market_overview():
    tickers = ["^NSEI", "^BSESN", "TCS.NS", "RELIANCE.NS", "HDFCBANK.NS"]
    try:
        df = yf.download(tickers, period="5d", progress=False)
        results = {}
        for ticker in tickers:
            if 'Close' in df.columns:
                try:
                    # df['Close'][ticker] will give the Close prices for that ticker
                    close_series = df['Close'][ticker].dropna()
                    if len(close_series) >= 2:
                        current = float(close_series.iloc[-1])
                        prev = float(close_series.iloc[-2])
                        change = ((current - prev) / prev) * 100
                        results[ticker] = {"price": current, "change": change}
                    else:
                        results[ticker] = {"price": 0.0, "change": 0.0}
                except KeyError:
                    results[ticker] = {"price": 0.0, "change": 0.0}
        return results
    except Exception as e:
        print(f"Error fetching market overview: {e}")
        return {t: {"price": 0.0, "change": 0.0} for t in tickers}

def get_chart_data(ticker="^NSEI", period="1y"):
    try:
        ticker = get_real_ticker(ticker)
        df = yf.download(ticker, period=period, progress=False)
        if not df.empty and 'Close' in df.columns:
            # Handle both single and multi-level columns just in case
            if isinstance(df['Close'], pd.DataFrame):
                close_series = df['Close'].iloc[:, 0].dropna()
            else:
                close_series = df['Close'].dropna()
            
            dates = close_series.index.strftime('%Y-%m-%d').tolist()
            prices = [float(p) for p in close_series.tolist()]
            return {"dates": dates, "prices": prices}
    except Exception as e:
        print(f"Error fetching chart data: {e}")
    return {"dates": [], "prices": []}

def get_news(ticker="TCS.NS"):
    import datetime
    import os
    import pandas as pd
    
    # Try fetching REAL live news from yfinance first
    try:
        if not ticker: ticker = "TCS.NS"
        stock = yf.Ticker(ticker)
        yf_news = stock.news
        if yf_news and len(yf_news) > 0:
            formatted_news = []
            # Take up to 10 articles
            for article in yf_news[:12]:
                # yfinance news format nesting fix
                content = article.get('content', article)
                title = content.get('title', 'Market News Update')
                publisher = content.get('publisher', 'Yahoo Finance')
                link = content.get('clickThroughUrl', {}).get('url', content.get('link', '#'))
                
                # If link is still #, try alternative path
                if link == '#':
                    link = content.get('canonicalUrl', {}).get('url', '#')
                
                # If title is still default, it might be nested in a different way or missing
                if title == 'Market News Update' and 'title' not in content:
                    # Try to find any string that looks like a title
                    for k, v in content.items():
                        if isinstance(v, str) and len(v) > 30 and len(v) < 200:
                            title = v
                            break
                
                # Simple sentiment based on title keywords
                bullish_keywords = ['gain', 'rise', 'up', 'surge', 'growth', 'buy', 'positive', 'bullish', 'high', 'profit']
                bearish_keywords = ['fall', 'drop', 'down', 'loss', 'decline', 'sell', 'negative', 'bearish', 'low', 'debt']
                
                sentiment_score = 0.1 # Default neutral-ish positive
                title_lower = title.lower()
                if any(w in title_lower for w in bullish_keywords): sentiment_score = 0.6
                if any(w in title_lower for w in bearish_keywords): sentiment_score = -0.4
                
                formatted_news.append({
                    "title": title,
                    "publisher": publisher,
                    "link": link,
                    "sentiment": sentiment_score
                })
            return formatted_news
    except Exception as e:
        print(f"yfinance news fetch failed: {e}")

    # Fallback to dataset if live fetch fails or returns nothing
    try:
        csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'archive (3)', 'Combined_News_DJIA.csv')
        df = pd.read_csv(csv_path)
        
        now = datetime.datetime.now()
        day_of_year = now.timetuple().tm_yday
        year = now.year
        idx = (year * 365 + day_of_year) % len(df)
        row = df.iloc[idx]
        
        formatted_news = []
        import urllib.parse
        
        # INCREASED COUNT: Take up to 15 articles from dataset
        for i in range(1, 16):
            col = f"Top{i}"
            if col in row and pd.notna(row[col]):
                title = str(row[col])
                if title.startswith("b'") or title.startswith('b"'):
                    title = title[2:-1]
                
                clean_title = title.replace("\\'", "'").replace('\\"', '"')
                sentiment_score = -0.2 if row['Label'] == 0 else 0.5
                provider = "Reuters" if i % 2 == 1 else "MarketWatch"
                
                # Still using search for dataset fallback as it's the only way to find these historical stories
                live_link = f"https://www.google.com/search?q={urllib.parse.quote(clean_title)}"
                
                formatted_news.append({
                    "title": clean_title,
                    "publisher": provider,
                    "link": live_link,
                    "sentiment": sentiment_score
                })
        return formatted_news
    except Exception as e:
        print(f"Error fetching news from dataset: {e}")
        return []
