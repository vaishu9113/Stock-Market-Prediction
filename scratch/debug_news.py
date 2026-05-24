import yfinance as yf
ticker = "TCS.NS"
stock = yf.Ticker(ticker)
news = stock.news
print(f"Number of news items: {len(news)}")
if news:
    print("First news item keys:", news[0].keys())
    print("First news item title:", news[0].get('title'))
    print("First news item link:", news[0].get('link'))
