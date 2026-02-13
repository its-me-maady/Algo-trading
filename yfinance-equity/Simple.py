from backtesting import Backtest
from backtesting.lib import Strategy
import ta
import pandas as pd

import data_gen

class SimpleStratergy(Strategy):
    bb_window = 20
    bb_std = 2.35
    long_ema = 185

    rsi_period = 14    
    rsi_lower = 26    
    rsi_upper = 68   

    stoploss_atr = 1.5      
    takeprofit_atr = 2.0    

    atr_period = 14 

    def init(self):
        close_series = pd.Series(self.data.Close)
        high_series = pd.Series(self.data.High)
        low_series = pd.Series(self.data.Low)

        self.bb_lower = self.I(ta.volatility.bollinger_lband, close_series, window=self.bb_window, window_dev=self.bb_std)
        self.bb_upper = self.I(ta.volatility.bollinger_hband, close_series, window=self.bb_window, window_dev=self.bb_std)
        
        self.rsi = self.I(ta.momentum.rsi, close_series, window=self.rsi_period)

        self.atr = self.I(ta.volatility.average_true_range, high_series, low_series, close_series, window=self.atr_period)

        self.ema = self.I(ta.trend.ema_indicator,close_series,window=self.long_ema)

    def next(self):
        if len(self.data) < max(self.bb_window, self.rsi_period, self.atr_period):
            return

        price = self.data.Close[-1]
        current_atr = self.atr[-1]
        current_rsi = self.rsi[-1]

        if not self.position:
            
            if price < self.bb_lower[-1] and current_rsi < self.rsi_lower and price > self.ema[-1]:
                
                sl_price = price - (current_atr * self.stoploss_atr)
                tp_price = price + (current_atr * self.takeprofit_atr)
                
                self.buy(sl=sl_price, tp=tp_price)

            elif price > self.bb_upper[-1] and current_rsi > self.rsi_upper and price < self.ema[-1]:
                
                sl_price = price + (current_atr * self.stoploss_atr)
                tp_price = price - (current_atr * self.takeprofit_atr)
                
                self.sell(sl=sl_price, tp=tp_price)

df = data_gen.get("5m","45d")
bt = Backtest(df, SimpleStratergy, margin=1/5, cash=2500,finalize_trades=True)
stats = bt.run()
print(stats)
bt.plot()

# dfs = data_gen.get_multi("5m","45d") 
# stats_all = []
# print(len(dfs))
# for df in dfs:
#     train_size = int(len(df) * 0.7)
#     train_data = df.iloc[:train_size]
#     test_data = df.iloc[train_size:]
#     bt_test = Backtest(test_data, SimpleStratergy, margin=1/5, cash=2500,finalize_trades=True)
#     stats_train = bt_test.optimize(
#         long_ema = [50,250,1],
#         maximize = 'Win Rate [%]',
#         method="sambo",
#         # constraint = lambda p: p.takeprofit_atr > p.stoploss_atr,
#     )
#     best_params = stats_train['_strategy']
#     print(f"Best Training Params: {best_params}")
#     bt_test = Backtest(test_data, SimpleStratergy, margin=1/5, cash=2500)
#     stats_test = bt_test.run(
#     bb_window = best_params.bb_window,
#         bb_std = best_params.bb_std,
#         rsi_period = best_params.rsi_period,
#         rsi_lower = best_params.rsi_lower,
#         rsi_upper = best_params.rsi_upper,
#         stoploss_atr = best_params.stoploss_atr,
#         takeprofit_atr = best_params.takeprofit_atr,
#         atr_period = best_params.atr_period
#     )
#     stats_all.append(stats_test)
#     print(f"OUT-OF-SAMPLE RESULT: Win Rate: {stats_test['Win Rate [%]']:.2f}% | Final Equity: ${stats_test['Equity Final [$]']:.2f}")
# print(stats_all)

# from backtesting.lib import plot_heatmaps
# from backtesting.lib import MultiBacktest
# dfs = data_gen.get_multi("5m","45d")
# bt = MultiBacktest(dfs,SimpleStratergy, margin=1/5, cash=2500,finalize_trades=True)
# heatmap = bt.optimize(
#         bb_window = range(10, 30, 2),
#         bb_std = [1.5, 2.0, 2.5, 3.0],
#
#         rsi_period = range(10, 20, 2),
#         rsi_lower = range(20, 40, 5),
#         rsi_upper = range(60, 80, 5),
#
#         stoploss_atr = [1.0, 1.5, 2.0, 2.5],
#         takeprofit_atr = range(2, 6),
#
#         maximize = 'Sharpe Ratio',
#         method="sambo",
#         constraint = lambda p: p.takeprofit_atr > p.stoploss_atr,
# )
# plot_heatmaps(heatmap.mean(axis=1))

