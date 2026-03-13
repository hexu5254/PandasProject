import pandas as pd

df = pd.read_csv(
    # 该参数表示数据在电脑的路径，引号前加r进行转义
    filepath_or_buffer=r'D:\BaiduSyncdisk\PandasProject\sh600887_上市至今.csv',
    # 该参数表示数据的分隔符，csv文件默认是逗号，可用notepad++打开查看
    sep = ',',
    # 该参数表示跳过数据文件的第一行，第二行会被作为表头
    skiprows=0,
    # 该参数表示只读前n行
    nrows=10,
    # 该参数表示指定列读为日期格式
    parse_dates=['交易日期'],
    # 该参数表示指定列读为index
    index_col=['交易日期'],
    # 该参数表示读入指定列，其他列不读入
    usecols=['交易日期','股票代码','股票名称','收盘价','涨跌幅','成交量', 'MACD_金叉死叉'],
    # 该参数表示遇到错误行不报错，直接跳过
    on_bad_lines='skip',
    # 该参数表示哪些值被识别为空值
    na_values=['NULL']
)

print(df)

# 输出dataframe有多少行、多少列
print(df.shape)
# 输出有多少行
print(df.shape[0])
# 输出有多少列
print(df.shape[1])
# 输出每一列的名字
print(df.columns)
for name in df.columns:
    print(name)
# 输出每一行的名字
print(df.index)
for index in df.index:
    print(index)
# 输出前三行
print(df.head(3))
# 随机输出三行
print(df.sample(n = 3))
# 输出百分之五十
print(df.sample(frac = 0.5))
# 输出汇总信息，mean表示平均值，count表示非缺失数量
print(df.describe())

# 当列太多时不换行
pd.set_option('expand_frame_repr', False)
# 设定每一列的最大宽度
pd.set_option('max_colwidth', 20)
print(df)

# 取指定列
print(df['股票代码'])
# 取指定多列，需要两个中括号
print(df[['股票代码', '收盘价']])

# 取指定行数据
print(df.loc['2026-03-10'])
# 取指定多行数据，先要让数据单调
df = df.sort_index()
print(df.loc['2026-02-25': '2026-03-10'])
# 表示取所有行的范围列
print(df.loc[:, '股票代码': '收盘价'])
# 表示取范围行的范围列
print(df.loc['2026-02-25': '2026-03-10', '股票代码': '收盘价'])

# 读取单个元素
print(df.at['2026-02-25', '股票代码'])

# 表示读取第一行的数据
print(df.iloc[0])
# 表示读取第二行到第三行数据
print(df.iloc[1:3])
# 表示读取所有上的第二列到第三列数据
print(df.iloc[:, 1:3])
# 表示读取第二行到第三行的第二列到第三列
print(df.iloc[1:3, 1:3])

# 表示某一列的所有数据加上后缀
print(df['股票名称'] + '_地产')
# 表示某一列的所有数据乘以100
print(df['收盘价'] * 100)
# 表示两两相乘
print(df['收盘价'] * df['成交量'])
# 表示新增一列
df['股票名称+行业'] = df['股票名称'] + '_地产'

# 算每列平均值
print(df['收盘价'].mean())
print(df[['收盘价', '成交量']].mean())
# 算每行两列的平均值
print(df[['收盘价', '成交量']].mean(axis=1))
# 最大值
print(df['收盘价'].max())
# 最小值
print(df['收盘价'].min())
# 标准差
print(df['收盘价'].std())
# 非空数据量
print(df['收盘价'].count())
# 中位数
print(df['收盘价'].median())
# 60%分数位
print(df['收盘价'].quantile(0.6))

# 读取上一行数据
df['昨天收盘价'] = df['收盘价'].shift(1)
print(df[['收盘价', '昨天收盘价']])
# 删除某一列
del df['昨天收盘价']
# 本行与上一行相减
df['涨跌'] = df['收盘价'].diff(-1)
print(df['涨跌'])
# 本行差值与上一行相除
df['涨跌幅'] = df['收盘价'].pct_change(-1)
print(df['涨跌幅'])

# 累加
df['成交量汇总'] = df['成交量'].cumsum()
print(df[['成交量', '成交量汇总']])
# 累乘获得资金曲线
df['资金曲线'] = (df['涨跌幅'] + 1.0).cumprod()
print(df['资金曲线'])
# 进行排名，ascending=True表示由低到高，pct表示排名百分比
df['收盘价_排名'] = df['收盘价'].rank(ascending=True, pct=False)
print(df[['收盘价', '收盘价_排名']])

# 表示每个数值出现的次数
print(df['股票代码'].value_counts())
# 只输出判断结果为True的行
print(df[df['股票代码'] == 'sz000002'])
# 只输出收盘价大于26的行
print(df[df['收盘价'] >= 26.0])
# 只输出index大于等于2026-02-26，且index小于等于2026-03-10的数据
print(df[(df.index >= '2026-02-26') & (df.index <= '2026-03-10')])

# # 只要有任意一列空值，整行删掉
# df['MACD_金叉死叉'].dropna(how='any')
# # 所有列为空，整行删掉
# df['MACD_金叉死叉'].dropna(how='all')
# # 将所有缺失值赋值为指定值
# df['MACD_金叉死叉'].fillna(value='没有金叉死叉')
# # 向上取最近的一个非空值进行赋值
# df['MACD_金叉死叉'].fillna(method='ffill')
# # 向下取最近的一个非空值进行赋值
# df['MACD_金叉死叉'].fillna(method='bfill')

# 判断是否空值
print(df.notnull())
print(df[df['MACD_金叉死叉'].notnull()])

# 按指定列排序，先重置index，ascending=1表示顺序排序
df.reset_index(inplace=True)
print(df.sort_values(by=['股票名称', '交易日期'], ascending=[1, 1]))

# 合并两个dataFrame
df1 = df.iloc[0:10][['股票代码', '收盘价', '涨跌幅']]
df2 = df.iloc[5:15][['股票代码', '收盘价', '涨跌幅']]
df3 = pd.concat([df1, df2], ignore_index=True)
print(df3)

# 去重
df3.drop_duplicates(
    subset=['股票代码', '收盘价'],
    keep='last',
    inplace=True
)

# 重命名
df.rename(columns={'MACD_金叉死叉': '金叉死叉'})

# 判断空
print(df.empty)

# 将行变成列，列变成行
print(df.T)

# 加上str之后，所有str函数都能用
print(df['股票代码'].str.len())

# 输出所有列的类型
print(df.dtypes)

# 转为时间格式
df['交易日期'] = pd.to_datetime(df['交易日期'])
print(df['交易日期'])

# 获取年
print(df['交易日期'].dt.isocalendar().year)
# 获取周
print(df['交易日期'].dt.isocalendar().week)
# 获取当年第几天
print(df['交易日期'].dt.dayofyear)
# 获取星期几
print(df['交易日期'].dt.weekday)
# 获取星期几[中文]
print(df['交易日期'].dt.day_name())
# 获取当月第几天
print(df['交易日期'].dt.day)
# 判断是否月初
print(df['交易日期'].dt.is_month_start)
# 判断是否月末
print(df['交易日期'].dt.is_month_end)
# 日期运算
print(df['交易日期'] + pd.Timedelta(days=1) - df['交易日期'])
# 获取最近三天的均值
print(df['收盘价'].rolling(3).mean())
print(df['收盘价'].rolling(3).max())
print(df['收盘价'].rolling(3).std())
# 获取从头到当前行的均值
print(df['收盘价'].expanding().mean())

# 导出csv文件
df.to_csv('output.csv', encoding='gbk', index=False)

