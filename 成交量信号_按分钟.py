"""
成交量信号 - 按分钟线
使用 akshare 的 stock_zh_a_hist_min_em 获取分钟 K 线，在分钟级别判断缩量/放量信号。
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta

# ========== 可调参数 ==========
SYMBOL = "601601"
PERIOD = "1"  # 分钟周期: "1", "5", "15", "30", "60"
# 取最近一个交易日的分钟数据（可改为具体日期，如 "2025-03-14 09:30:00"）
TRADE_DATE = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
START_DT = f"{TRADE_DATE} 09:30:00"
END_DT = f"{TRADE_DATE} 15:00:00"
# 均量线周期（按 K 线根数：1 分钟下 20 根≈20 分钟，60 根≈1 小时）
MA5, MA10, MA20 = 5, 10, 20

# 1. 获取分钟线数据（东方财富接口，单次最多约 20000 条）
df = ak.stock_zh_a_hist_min_em(
    symbol=SYMBOL,
    start_date=START_DT,
    end_date=END_DT,
    period=PERIOD,
    adjust="",
)
if df is None or df.empty:
    raise SystemExit(f"未取到数据，请检查日期 {START_DT} ~ {END_DT} 及代码 {SYMBOL}")

# 列名以 akshare 实际返回为准，常见为：时间、开盘、收盘、最高、最低、成交量
# 若你的版本列名不同，请改下面两行
col_close = "收盘"
col_vol = "成交量"

df["MA5_VOL"] = df[col_vol].rolling(MA5).mean()
df["MA10_VOL"] = df[col_vol].rolling(MA10).mean()
df["MA20_VOL"] = df[col_vol].rolling(MA20).mean()

# 2. 取最近两根 K 线
latest = df.iloc[-1]
prev = df.iloc[-2]

# 3. 生成信号（逻辑与日线版一致，表述改为“本根/上一根”）
signals = []
if latest[col_close] > prev[col_close] and latest[col_vol] < latest["MA5_VOL"]:
    signals.append("【缩量反弹】本根上涨但缩量，无量反弹，谨慎")
if latest[col_close] < prev[col_close] and latest[col_vol] > latest["MA5_VOL"]:
    signals.append("【放量下跌】本根下跌放量，抛压大")
if latest[col_vol] < latest["MA5_VOL"] and latest["MA5_VOL"] < latest["MA10_VOL"]:
    signals.append("【缩量回调】近期回调缩量，抛压减轻")
if latest[col_vol] < latest["MA10_VOL"]:
    signals.append("【量能不足】当前成交量低于 10 根均量，上涨动能弱")

# 4. 输出
time_col = "时间" if "时间" in df.columns else df.columns[0]
print(f"周期: {PERIOD} 分钟 | 数据区间: {START_DT} ~ {END_DT}")
print(f"最新时间: {latest[time_col]}")
print(f"收盘价: {latest[col_close]:.2f} 元")
print(f"成交量: {latest[col_vol]:.2f}")
print(f"MA{MA5}: {latest['MA5_VOL']:.2f} | MA{MA10}: {latest['MA10_VOL']:.2f} | MA{MA20}: {latest['MA20_VOL']:.2f}")
print("\n信号:")
for s in signals:
    print(" -", s)
