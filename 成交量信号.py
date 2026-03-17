import akshare as ak
import pandas as pd

# 1. 获取日线数据
df = ak.stock_zh_a_hist(
    symbol="600887",
    period="daily",
    start_date="20260201",
    end_date="20260313",
    adjust="qfq"
)

# 2. 计算均量线+ k
df["MA5_VOL"] = df["成交量"].rolling(5).mean()
df["MA10_VOL"] = df["成交量"].rolling(10).mean()
df["MA20_VOL"] = df["成交量"].rolling(20).mean()

# 3. 提取最新数据
latest = df.iloc[-1]
prev = df.iloc[-2]

# 4. 自动生成信号
signals = []
# 缩量上涨
if latest["收盘"] > prev["收盘"] and latest["成交量"] < latest["MA5_VOL"]:
    signals.append("【缩量反弹】今日上涨但缩量，无量反弹，谨慎")
# 放量下跌
if latest["收盘"] < prev["收盘"] and latest["成交量"] > latest["MA5_VOL"]:
    signals.append("【放量下跌】下跌放量，抛压大")
# 缩量回调
if latest["成交量"] < latest["MA5_VOL"] and latest["MA5_VOL"] < latest["MA10_VOL"]:
    signals.append("【缩量回调】近期回调缩量，抛压减轻")
# 量能不足
if latest["成交量"] < latest["MA10_VOL"]:
    signals.append("【量能不足】当前成交量低于10日均量，上涨动能弱")

# 输出
print(f"收盘价: {latest['收盘']:.2f} 元")
print(f"成交量: {latest['成交量']:.2f} 万手")
print(f"MA5: {latest['MA5_VOL']:.2f} 万手 | MA10: {latest['MA10_VOL']:.2f} 万手")
print("\n信号:")
for s in signals:
    print("-", s)