from tradingview_screener import Query, Column
import yfinance as yf
import pandas as pd
import datetime,random

def get(intervel,duration):
    q = (Query()
        .select("name", "market_cap_basic", "close")
        .set_markets("india")
        .where(Column("exchange").like("NSE"))
        .where(Column("close").between(150, 200))
        .order_by("market_cap_basic", ascending=False)
        .limit(5)
    ).get_scanner_data()

    tv_tickers = q[1]["ticker"].to_list() 

    yahoo_tickers = [ticker.replace("NSE:", "") + ".NS" for ticker in tv_tickers]

    while True:
        ticker = yahoo_tickers[random.randint(0,4)]
        print(ticker)
        df = yf.Ticker(ticker).history(period=duration,interval=intervel)    
        if not df.empty:
            break
    return df


def get_multi(intervel,duration):
    q = (Query()
        .select("name", "market_cap_basic", "close")
        .set_markets("india")
        .where(Column("exchange").like("NSE"))
        .where(Column("close").between(150, 300))
        .order_by("market_cap_basic", ascending=False)
        .limit(20)
    ).get_scanner_data()

    tv_tickers = q[1]["ticker"].to_list() 

    yahoo_tickers = [ticker.replace("NSE:", "") + ".NS" for ticker in tv_tickers]

    dfs = []
    for ticker in yahoo_tickers:
        print(ticker)
        df = yf.Ticker(ticker).history(period=duration,interval=intervel)    
        if not df.empty:
            dfs.append(df)

    return dfs
