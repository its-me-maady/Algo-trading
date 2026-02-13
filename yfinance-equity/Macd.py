from backtesting import Backtest
from backtesting.lib import Strategy, crossover
import ta

import data_gen



class MACDStratergy(Strategy):

    # macd_fast_window = 12
    # macd_slow_window = 26
    # macd_signal_window = 9
    # ema_window = 50

    macd_fast_window=19
    macd_slow_window=43
    macd_signal_window=19
    ema_window=59

    rsi_window = 14

    sl_pct = 1.2
    tp_pct = 2

    atr_window = 13

    def init(self):

        high_price = self.data.High.s
        low_price = self.data.Low.s
        close_price = self.data.Close.s

        macd_indicator = ta.trend.MACD(
            close_price,
            window_slow=self.macd_slow_window,
            window_fast=self.macd_fast_window,
            window_sign=self.macd_signal_window,
            fillna=False
        )

        self.macd_signal = self.I(macd_indicator.macd_signal)
        self.macd_line = self.I(macd_indicator.macd)
        self.ema = self.I(ta.trend.ema_indicator,close_price,self.ema_window)
        self.atr = self.I(
            ta.volatility.average_true_range,
            high=high_price,
            low=low_price,
            close=close_price,
            window=self.atr_window,
        )
        
        rsi_indicator = ta.momentum.RSIIndicator(close_price, window=self.rsi_window)
        self.rsi = self.I(rsi_indicator.rsi)

    def next(self):

        tp = self.atr[-1]*self.tp_pct
        sl = self.atr[-1]*self.sl_pct
        price = self.data.Close[-1]

        if (crossover(self.macd_line, self.macd_signal) and 
            price > self.ema[-1] and 
            self.rsi[-1] > 50):

            if self.position.is_short:
                self.position.close()
            
            if not self.position.is_long:
                self.buy(sl=price - sl, tp=price + tp)


        elif (crossover(self.macd_signal, self.macd_line) and 
              price < self.ema[-1] and
              self.rsi[-1] < 50):           

            if self.position.is_long:
                self.position.close()
            
            if not self.position.is_short:
                self.sell(sl=price + sl, tp=price - tp)
            
            
df = data_gen.get("5m","59d")
bt = Backtest(df,MACDStratergy,cash=2500,margin=1/5,finalize_trades=True)

# stats = bt.run()
# bt.plot()
# print(stats)

# stats = bt.optimize(
#     macd_fast_window = range(8,50,1),
#     macd_slow_window = range(5,30,1),
#     macd_signal_window = range(5,20,1),
#     ema_window = range(40,200,5),
#     rsi_window = range(10,25,1),
#     maximize="Sharpe Ratio",
#     method="sambo"
# )
# print(stats,"\n",stats["_strategy"])

dfs = data_gen.get_multi("5m","59d")
stats_master = []
for df in dfs:
    bt = Backtest(df,MACDStratergy,cash=2500,margin=1/5,finalize_trades=True)
    stats= bt.run()
    stats_master.append({
        "Sharpe Ratio" : stats["Sharpe Ratio"],
        "Win Rate" : stats["Win Rate [%]"],
        "Final Equity" : stats["Equity Final [$]"]
    })
print(stats_master)
