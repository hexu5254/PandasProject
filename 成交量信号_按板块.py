# -*- coding: utf-8 -*-
"""
按板块判断成交量信号
基于 成交量信号.py 的逻辑，对行业板块/概念板块的日线做同样的量价信号判断。
支持：指定单个板块、多个板块、或遍历全行业/全概念。
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta

# 默认取最近约 60 个交易日用于计算均量
_end = datetime.now()
_start = _end - timedelta(days=120)
START_DATE = _start.strftime("%Y%m%d")
END_DATE = _end.strftime("%Y%m%d")


def _calc_signals(df):
    """与 成交量信号.py 一致的 4 类信号。df 需含 收盘、成交量、MA5_VOL、MA10_VOL、MA20_VOL。"""
    if df is None or len(df) < 2:
        return []
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    signals = []
    if latest["收盘"] > prev["收盘"] and latest["成交量"] < latest["MA5_VOL"]:
        signals.append("【缩量反弹】今日上涨但缩量，无量反弹，谨慎")
    if latest["收盘"] < prev["收盘"] and latest["成交量"] > latest["MA5_VOL"]:
        signals.append("【放量下跌】下跌放量，抛压大")
    if latest["成交量"] < latest["MA5_VOL"] and latest["MA5_VOL"] < latest["MA10_VOL"]:
        signals.append("【缩量回调】近期回调缩量，抛压减轻")
    if latest["成交量"] < latest["MA10_VOL"]:
        signals.append("【量能不足】当前成交量低于10日均量，上涨动能弱")
    return signals


def get_board_hist_industry(symbol, start_date=START_DATE, end_date=END_DATE):
    """获取行业板块日线。symbol 为板块名称，如 '小金属'、'银行'。"""
    try:
        df = ak.stock_board_industry_hist_em(
            symbol=symbol, start_date=start_date, end_date=end_date, period="日k", adjust=""
        )
    except Exception as e:
        return None, str(e)
    if df is None or df.empty:
        return None, "无数据"
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.sort_values("日期").reset_index(drop=True)
    df["MA5_VOL"] = df["成交量"].rolling(5).mean()
    df["MA10_VOL"] = df["成交量"].rolling(10).mean()
    df["MA20_VOL"] = df["成交量"].rolling(20).mean()
    return df, None


def get_board_hist_concept(symbol, start_date=START_DATE, end_date=END_DATE):
    """获取概念板块日线。symbol 为板块名称。"""
    try:
        df = ak.stock_board_concept_hist_em(
            symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust=""
        )
    except Exception as e:
        return None, str(e)
    if df is None or df.empty:
        return None, "无数据"
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.sort_values("日期").reset_index(drop=True)
    df["MA5_VOL"] = df["成交量"].rolling(5).mean()
    df["MA10_VOL"] = df["成交量"].rolling(10).mean()
    df["MA20_VOL"] = df["成交量"].rolling(20).mean()
    return df, None


def run_one_board(name, board_type="industry", start_date=START_DATE, end_date=END_DATE):
    """对单个板块计算信号并打印。board_type: 'industry' 或 'concept'。"""
    if board_type == "industry":
        df, err = get_board_hist_industry(name, start_date, end_date)
    else:
        df, err = get_board_hist_concept(name, start_date, end_date)
    if err:
        print(f"[{name}] 获取失败: {err}")
        return
    signals = _calc_signals(df)
    latest = df.iloc[-1]
    print(f"\n{'='*50}")
    print(f"板块: {name} ({'行业' if board_type == 'industry' else '概念'})")
    print(f"日期: {latest['日期'].strftime('%Y-%m-%d')}")
    print(f"收盘: {latest['收盘']:.2f}  成交量: {latest['成交量']:.0f}")
    print(f"MA5: {latest['MA5_VOL']:.0f}  MA10: {latest['MA10_VOL']:.0f}  MA20: {latest['MA20_VOL']:.0f}")
    print("信号:")
    for s in signals:
        print("  -", s)
    if not signals:
        print("  (无上述四类量价信号)")


def run_multi_boards(names, board_type="industry", start_date=START_DATE, end_date=END_DATE):
    """对多个板块依次计算并打印。"""
    for name in names:
        run_one_board(name, board_type=board_type, start_date=start_date, end_date=end_date)


def run_all_industry(start_date=START_DATE, end_date=END_DATE, max_boards=None):
    """遍历所有行业板块并输出有信号的板块。max_boards 限制数量，None 表示全部。"""
    try:
        listing = ak.stock_board_industry_name_em()
    except Exception as e:
        print("获取行业板块列表失败:", e)
        return
    names = listing["板块名称"].tolist()
    if max_boards is not None:
        names = names[: max_boards]
    print(f"共 {len(names)} 个行业板块，日期范围 {start_date} ~ {end_date}")
    run_multi_boards(names, board_type="industry", start_date=start_date, end_date=end_date)


def run_all_concept(start_date=START_DATE, end_date=END_DATE, max_boards=None):
    """遍历所有概念板块并输出。max_boards 限制数量。"""
    try:
        listing = ak.stock_board_concept_name_em()
    except Exception as e:
        print("获取概念板块列表失败:", e)
        return
    names = listing["板块名称"].tolist()
    if max_boards is not None:
        names = names[: max_boards]
    print(f"共 {len(names)} 个概念板块，日期范围 {start_date} ~ {end_date}")
    run_multi_boards(names, board_type="concept", start_date=start_date, end_date=end_date)


if __name__ == "__main__":
    # 使用方式 1：指定单个/多个板块（行业）
    run_one_board("银行", board_type="industry")
    run_one_board("小金属", board_type="industry")

    # 使用方式 2：指定概念板块
    # run_one_board("绿色电力", board_type="concept")

    # 使用方式 3：跑全部行业（可先限制条数试跑）
    # run_all_industry(max_boards=5)

    # 使用方式 4：跑全部概念
    # run_all_concept(max_boards=5)
