import yfinance as yf
ticker = "TCS.NS"
stock = yf.Ticker(ticker)
news = stock.news
print(f"Number of news items: {len(news)}")
if news:
    article = news[0]
    content = article.get('content', article)
    title = content.get('title', 'N/A')
    link = content.get('clickThroughUrl', {}).get('url', content.get('link', 'N/A'))
    print(f"Title: {title}")
    print(f"Link: {link}")
