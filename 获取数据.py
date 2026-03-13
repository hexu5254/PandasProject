import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime


def calculate_macd(df, short=12, long=26, signal=9):
    """
    计算MACD指标并标记金叉/死叉
    """
    exp1 = df['收盘价'].ewm(span=short, adjust=False).mean()
    exp2 = df['收盘价'].ewm(span=long, adjust=False).mean()
    macd = exp1 - exp2
    signal_line = macd.ewm(span=signal, adjust=False).mean()

    df['MACD'] = macd
    df['MACD_Signal'] = signal_line
    df['MACD_Hist'] = macd - signal_line

    # 判断金叉死叉
    df['MACD_金叉死叉'] = ''
    for i in range(1, len(df)):
        if df.loc[i - 1, 'MACD'] < df.loc[i - 1, 'MACD_Signal'] and \
                df.loc[i, 'MACD'] > df.loc[i, 'MACD_Signal']:
            df.loc[i, 'MACD_金叉死叉'] = '金叉'
        elif df.loc[i - 1, 'MACD'] > df.loc[i - 1, 'MACD_Signal'] and \
                df.loc[i, 'MACD'] < df.loc[i, 'MACD_Signal']:
            df.loc[i, 'MACD_金叉死叉'] = '死叉'

    return df


# 获取万科A历史行情数据（日线），上市至今
stock_code = "600887"
stock_name = "伊利"
# akshare 的 symbol 需要 6 位数字，不带 sz/sh 前缀
symbol = stock_code[2:] if stock_code.startswith(("sz", "sh")) else stock_code
start_date = "19900101"  # A股早期起点，接口会从该股上市日返回
end_date = datetime.now().strftime("%Y%m%d")
df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date)

# 接口返回空或无列时给出明确提示
if df is None or df.empty or len(df.columns) == 0:
    raise ValueError(
        "未获取到数据或列名为空。请检查：1) 股票代码与日期范围 2) 网络连接 3) akshare 版本与接口是否变更"
    )

# 按实际列名重命名（兼容东财中文列名与部分版本英文列名）
rename_dongcai = {
    '日期': '交易日期',
    '开盘': '开盘价',
    '收盘': '收盘价',
    '最高': '最高价',
    '最低': '最低价',
    '成交量': '成交量',
    '成交额': '成交额',
    '振幅': '振幅',
    '涨跌幅': '涨跌幅',
    '涨跌额': '涨跌额',
    '换手率': '换手率',
}
rename_english = {
    'date': '交易日期',
    'open': '开盘价',
    'close': '收盘价',
    'high': '最高价',
    'low': '最低价',
    'volume': '成交量',
    'amount': '成交额',
    'pct_chg': '涨跌幅',
    'pct_change': '涨跌幅',
}
actual_cols = df.columns.tolist()
if '日期' in actual_cols:
    df.rename(columns={k: v for k, v in rename_dongcai.items() if k in actual_cols}, inplace=True)
elif 'date' in actual_cols:
    df.rename(columns={k: v for k, v in rename_english.items() if k in actual_cols}, inplace=True)
else:
    raise KeyError(f"无法识别的列名，当前列为: {actual_cols}")
# 若缺少涨跌幅则用收盘价计算
if '涨跌幅' not in df.columns and '收盘价' in df.columns:
    df['涨跌幅'] = df['收盘价'].pct_change() * 100

# 添加股票代码和名称
df['股票代码'] = stock_code
df['股票名称'] = stock_name

# 调整列顺序
cols = ['股票代码', '股票名称', '交易日期', '收盘价', '涨跌幅', '成交量']
df = df[cols]

# 计算MACD金叉死叉
df = calculate_macd(df)

# 按交易日期降序排列（和你截图一致）
df = df.sort_values('交易日期', ascending=False).reset_index(drop=True)

# 显示前几条
print(df[['股票代码', '股票名称', '交易日期', '收盘价', '涨跌幅', '成交量', 'MACD_金叉死叉']].head(20))

# 保存为 CSV（上市至今全量）
csv_path = f"{stock_code}_上市至今.csv"
df.to_csv(csv_path, index=False, encoding="utf-8-sig")
print(f"\n已保存至: {csv_path}，共 {len(df)} 条记录")