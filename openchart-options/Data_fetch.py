import yfinance as yf

df = yf.Ticker("^NSEI")

print(df.options)
