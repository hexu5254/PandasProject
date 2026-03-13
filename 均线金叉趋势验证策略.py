import pandas as pd
import akshare as ak


# 1. 用akshare获取沪深300指数真实数据（2020-2025）
# 指数代码：sh000300（沪深300），指标包含日期、开盘价、收盘价、成交量等
# 使用东方财富接口（新浪接口常因返回格式变化报 KeyError: 'date'）
def get_hs300_data():
    df = ak.stock_zh_index_daily_em(
        symbol="sh000300",
        start_date="20250101",
        end_date="20260312",
    )
    # 返回列：date, open, close, high, low, volume, amount
    df['date'] = pd.to_datetime(df['date'])
    df = df[(df['date'] >= '2025-01-01') & (df['date'] <= '2026-03-12')]
    # 重命名列（适配后续策略代码）
    df.rename(columns={
        'date': '日期',
        'close': '收盘价',
        'volume': '成交量'
    }, inplace=True)
    # 设置日期为索引
    df = df.set_index('日期')
    # 处理缺失值（避免计算均线报错）
    df = df.ffill().dropna()
    return df


# 获取数据
df = get_hs300_data()
print("数据预览：")
print(df[['收盘价', '成交量']].head())

# 2. 计算均线和辅助指标
df['ma_short'] = df['收盘价'].rolling(window=5).mean()  # 5日短期均线
df['ma_long'] = df['收盘价'].rolling(window=20).mean()  # 20日长期均线
df['ma_long_gradient'] = df['ma_long'].diff(3)  # 3天长期均线斜率
df['vol_ma5'] = df['成交量'].rolling(window=5).mean()  # 5日均量

# 3. 定义买入/卖出条件
df['buy_signal'] = (df['ma_short'] >= df['ma_long']) & \
                   (df['收盘价'] >= df['ma_long']) & \
                   (df['ma_long_gradient'] > 0) & \
                   (df['成交量'] >= df['vol_ma5'])
df['sell_signal'] = (df['ma_short'] < df['ma_long'])

# 4. 模拟交易（记录持仓、收益）
df['持仓'] = 0
df['收益'] = 0
position = 0  # 持仓状态：0空仓，1持仓
buy_price = 0  # 买入价

# 遍历数据，执行交易逻辑
for i in range(len(df)):
    # 跳过均线未生成的初期数据（前20天无20日均线）
    if pd.isna(df.iloc[i]['ma_long']):
        continue

    # 买入信号：空仓时触发
    if df.iloc[i]['buy_signal'] and position == 0:
        position = 1
        buy_price = df.iloc[i]['收盘价']
        df.iloc[i, df.columns.get_loc('持仓')] = 1
        print(f"买入：{df.index[i]}，价格：{buy_price:.2f}")

    # 卖出信号：持仓时触发
    elif df.iloc[i]['sell_signal'] and position == 1:
        position = 0
        sell_price = df.iloc[i]['收盘价']
        df.iloc[i, df.columns.get_loc('持仓')] = 0
        single_return = (sell_price - buy_price) / buy_price  # 单次收益
        df.iloc[i, df.columns.get_loc('收益')] = single_return
        print(f"卖出：{df.index[i]}，价格：{sell_price:.2f}，单次收益：{single_return:.2%}")

    # 持有中
    else:
        df.iloc[i, df.columns.get_loc('持仓')] = position

# 5. 统计策略表现（扣减手续费更贴近实战，默认双边手续费0.1%）
commission = 0.001  # 单次交易手续费0.1%
total_trades = df[df['收益'] != 0].shape[0]  # 总交易次数
total_return = df['收益'].sum() - total_trades * commission  # 总收益（扣手续费）
win_trades = df[df['收益'] > 0].shape[0]
win_rate = win_trades / total_trades if total_trades > 0 else 0  # 胜率

# 输出回测结果
print("\n===== 策略回测结果 =====")
print(f"总交易次数：{total_trades}")
print(f"总收益率（扣手续费）：{total_return:.2%}")
print(f"胜率：{win_rate:.2%}")
print(f"盈利交易数：{win_trades}，亏损交易数：{total_trades - win_trades if total_trades > 0 else 0}")