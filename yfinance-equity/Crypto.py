from backtesting import Backtest, Strategy
from backtesting.lib import crossover
import pandas as pd
import yfinance

# 1. Define your Strategy
class CryptoFuturesBot(Strategy):
    n1 = 10
    n2 = 20

    def init(self):
        # Precompute indicators
        self.sma_fast = self.I(lambda x: pd.Series(x).rolling(self.n1).mean(), self.data.Close)
        self.sma_slow = self.I(lambda x: pd.Series(x).rolling(self.n2).mean(), self.data.Close)

    def next(self):
        # Buy Logic (Long)
        if crossover(self.sma_fast, self.sma_slow):
            self.buy()
            
        # Sell Logic (Short)
        elif crossover(self.sma_slow, self.sma_fast):
            self.sell()


data = yfinance.download("BTC-USD",interval='1m')
# 2. Run the Backtest
# data must be a DataFrame with Open, High, Low, Close columns
bt = Backtest(data, CryptoFuturesBot, 
              cash=2500, 
              margin=0.1,         # 0.1 = 10x Leverage
              commission=0.0005,  # 0.05% typical for Delta India
              exclusive_orders=True)

stats = bt.run()
print(stats)
bt.plot()
