from backtesting import Backtest
from backtesting.lib import Strategy,barssince
from pandas.core import window
import ta
import numpy as np

import data_gen

class BollingerVwapStrategy(Strategy):
    bb_window = 20
    bb_std = 1.6

    rsi_window = 6

    def init(self):
        close = self.data.Close.s
        high = self.data.High.s
        low = self.data.Low.s
        vol = self.data.Volume.s

        # 1. Bollinger Bands
        self.bb = ta.volatility.BollingerBands(close, window=self.bb_window, window_dev=self.bb_std)
        self.bb_high = self.I(self.bb.bollinger_hband)
        self.bb_low = self.I(self.bb.bollinger_lband)

        # 2. VWAP (Manual calculation for backtesting.py compatibility)
        # Typical Price * Volume / Cumulative Volume
        tp = (high + low + close) / 3
        self.vwap = self.I(lambda: (tp * vol).cumsum() / vol.cumsum(),name="VWAP")

        self.rsi = self.I(ta.momentum.rsi,close,window=self.rsi_window)

        self.psar_up = self.I(ta.trend.psar_up, high, low, close)
        self.psar_down = self.I(ta.trend.psar_down, high, low, close)


    def next(self):
        price = self.data.Close[-1]
        
        buy_signal = barssince(self.data.Close > self.bb_high) > 1
        sell_signal = barssince(self.data.Close < self.bb_low) > 1

        if self.position:
            if self.position.is_long and not np.isnan(self.psar_down[-1]):
                self.position.close()
            elif self.position.is_short and not np.isnan(self.psar_up[-1]):
                self.position.close()
            return 

        else:
            if buy_signal and price > self.vwap[-1] and self.rsi[-1] > 70 :
                self.buy()
            
            elif sell_signal and price < self.vwap[-1] and self.rsi[-1] < 30 :
                self.sell()

            
df = data_gen.get("5m","59d")
bt = Backtest(df,BollingerVwapStrategy,cash=2500,margin=1/5,finalize_trades=True)

stats = bt.run()
bt.plot()
print(stats,stats["_trades"])

# stats = bt.optimize(
#     vol_multiplier = np.arange(.5,2.5,.1),
#     maximize="Win Rate [%]",
#     method="sambo"
# )
# print(stats,"\n",stats["_strategy"])

# dfs = data_gen.get_multi("5m","59d")
# stats_master = []
# for df in dfs:
#     bt = Backtest(df,BollingerVwapStrategy,commission=.001,cash=2500,margin=1/5,finalize_trades=True)
#     stats= bt.run()
#     stats_master.append({
#         "Sharpe Ratio" : stats["Sharpe Ratio"],
#         "Win Rate" : stats["Win Rate [%]"],
#         "Final Equity" : stats["Equity Final [$]"],
#         "Avg Trade %": stats["Avg. Trade [%]"]
#     })
# print(stats_master)

