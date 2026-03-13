"""
筛选「成交量上涨动力强」的股票：
- 当日收涨
- 成交量 > MA5 且 > MA10（放量上涨，资金参与度高）
- 可选：连续 2 日放量或量能递增，增强信号
- 提供类可查看筛选出的股票今日实时股价与涨跌幅
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import os

# ---------- 参数 ----------
# 股票池：沪深300 成分股（可改为 "000016" 上证50 或全市场代码列表）
INDEX_SYMBOL = "000300"
# 回溯交易日数（需 >= 20 以便算 MA20）
LOOKBACK_DAYS = 30
# 最少需要的数据行数（不足则跳过）
MIN_ROWS = 21


def get_constituents(symbol="000300"):
    """获取指数成分股代码列表。"""
    try:
        df = ak.index_stock_cons(symbol=symbol)
        # 兼容不同版本列名（第一列一般为代码）
        code_col = df.iloc[:, 0]
        codes = code_col.astype(str).str.replace(r"\D", "", regex=True).str.zfill(6).tolist()
        codes = [c for c in codes if len(c) == 6]
        return codes if codes else ["600048", "601601", "000001", "000002", "600519"]
    except Exception as e:
        print(f"获取成分股失败({symbol}): {e}，改用示例股票池")
        return ["600048", "601601", "000001", "000002", "600519"]


def get_name_map(codes):
    """根据股票代码获取名称（用于展示）。"""
    try:
        all_stocks = ak.stock_info_a_code_name()
        if "code" in all_stocks.columns:
            all_stocks["code"] = all_stocks["code"].astype(str).str.zfill(6)
            return dict(zip(all_stocks["code"], all_stocks["name"]))
    except Exception:
        pass
    return {c: c for c in codes}


def is_strong_volume_up(df):
    """
    判断最新一日是否「成交量上涨动力强」：
    - 收盘价上涨
    - 成交量 > MA5 且 成交量 > MA10（放量）
    返回 (是否满足, 最新一行 series 或 None)
    """
    if df is None or len(df) < MIN_ROWS:
        return False, None
    df = df.copy()
    df["MA5_VOL"] = df["成交量"].rolling(5).mean()
    df["MA10_VOL"] = df["成交量"].rolling(10).mean()
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    # 收涨
    if latest["收盘"] <= prev["收盘"]:
        return False, None
    # 放量：大于 5 日、10 日均量
    if pd.isna(latest["MA5_VOL"]) or pd.isna(latest["MA10_VOL"]):
        return False, None
    if latest["成交量"] <= latest["MA5_VOL"] or latest["成交量"] <= latest["MA10_VOL"]:
        return False, None
    return True, latest


class VolumeStrongRealtimeViewer:
    """
    成交量上涨动力强列表的实时行情查看器：
    可加载筛选结果 CSV，并查询这些股票今日实时股价与涨跌幅。
    """

    def __init__(self, csv_path=None, codes=None):
        """
        csv_path: 成交量上涨动力强列表.csv 的路径，优先使用
        codes: 若未传 csv_path，可直接传股票代码列表，如 ["000002", "600519"]
        """
        self.codes = []
        self.name_map = {}
        if csv_path and os.path.isfile(csv_path):
            df = pd.read_csv(csv_path, encoding="utf-8-sig")
            # 列名可能是 代码 或 code
            code_col = "代码" if "代码" in df.columns else "code"
            name_col = "名称" if "名称" in df.columns else "name"
            if code_col in df.columns:
                self.codes = df[code_col].astype(str).str.replace(r"\D", "", regex=True).str.zfill(6).drop_duplicates().tolist()
            if name_col in df.columns:
                self.name_map = dict(zip(df[code_col].astype(str).str.zfill(6), df[name_col]))
        if codes:
            self.codes = [str(c).replace("sh", "").replace("sz", "").zfill(6) for c in codes]
        self.codes = list(dict.fromkeys(self.codes))  # 去重保序

    def get_realtime_quotes(self):
        """
        获取筛选列表中股票的今日实时行情（现价、涨跌幅等）。
        返回 DataFrame，若接口失败返回空 DataFrame。
        """
        if not self.codes:
            print("未加载任何股票代码，请指定 csv_path 或 codes。")
            return pd.DataFrame()

        try:
            spot = ak.stock_zh_a_spot_em()
        except Exception as e:
            print(f"获取实时行情失败: {e}")
            return pd.DataFrame()

        # 兼容列名：akshare 常见为 代码、名称、最新价、涨跌幅、涨跌额、成交量、成交额
        code_col = "代码" if "代码" in spot.columns else "code"
        if code_col not in spot.columns:
            code_col = spot.columns[0]
        spot["_code"] = spot[code_col].astype(str).str.replace(r"\D", "", regex=True).str.zfill(6)
        sub = spot[spot["_code"].isin(self.codes)].copy()

        if sub.empty:
            print("实时行情中未匹配到列表中的股票，请确认代码或稍后重试。")
            return pd.DataFrame()

        # 统一列名便于展示（兼容 akshare 不同版本列名）
        name_col = "名称" if "名称" in sub.columns else "name"
        price_col = "最新价" if "最新价" in sub.columns else "price"
        pct_col = "涨跌幅" if "涨跌幅" in sub.columns else "pct_chg"
        change_col = "涨跌额" if "涨跌额" in sub.columns else "change"
        vol_col = "成交量" if "成交量" in sub.columns else "volume"

        result = pd.DataFrame()
        result["代码"] = sub["_code"].values
        result["名称"] = sub[name_col].values if name_col in sub.columns else result["代码"].map(self.name_map)
        result["最新价"] = sub[price_col].values if price_col in sub.columns else None
        result["涨跌幅%"] = sub[pct_col].values if pct_col in sub.columns else None
        result["涨跌额"] = sub[change_col].values if change_col in sub.columns else None
        result["成交量"] = sub[vol_col].values if vol_col in sub.columns else None
        return result

    def show_realtime(self, save_csv=True):
        """
        打印今日实时股价与涨跌幅到控制台；
        若 save_csv=True，另存为 CSV，文件名与表内均标注当前时间。
        """
        df = self.get_realtime_quotes()
        if df.empty:
            return pd.DataFrame()
        # 按涨跌幅排序，涨幅高的在前
        if "涨跌幅%" in df.columns:
            s = pd.to_numeric(df["涨跌幅%"], errors="coerce")
            df = df.loc[s.sort_values(ascending=False).index].reset_index(drop=True)
        now = datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        df.insert(0, "查询时间", time_str)
        print("\n=== 成交量上涨动力强 · 今日实时行情 ===\n")
        print(df.to_string(index=False))
        if save_csv:
            file_ts = now.strftime("%Y%m%d_%H%M%S")
            csv_path = f"成交量上涨动力强_实时_{file_ts}.csv"
            df.to_csv(csv_path, index=False, encoding="utf-8-sig")
            print(f"\n已保存: {csv_path}（查询时间: {time_str}）")
        return df


def main():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=LOOKBACK_DAYS * 2)  # 多取几天以防节假日
    start_str = start_date.strftime("%Y%m%d")
    end_str = end_date.strftime("%Y%m%d")

    print("正在获取成分股...")
    codes = get_constituents(INDEX_SYMBOL)
    name_map = get_name_map(codes)
    print(f"股票池数量: {len(codes)}")

    results = []
    for i, symbol in enumerate(codes):
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_str,
                end_date=end_str,
                adjust="qfq",
            )
            ok, row = is_strong_volume_up(df)
            if ok and row is not None:
                name = name_map.get(symbol, symbol)
                # 日涨幅
                prev_close = df.iloc[-2]["收盘"]
                pct = (row["收盘"] / prev_close - 1) * 100 if prev_close else 0
                results.append({
                    "代码": symbol,
                    "名称": name,
                    "收盘": row["收盘"],
                    "日涨幅%": round(pct, 2),
                    "成交量": row["成交量"],
                    "MA5_VOL": row["MA5_VOL"],
                    "MA10_VOL": row["MA10_VOL"],
                })
        except Exception as e:
            if (i + 1) % 50 == 0:
                print(f"  已处理 {i+1}/{len(codes)} ...")
            continue

    # 按日涨幅排序
    result_df = pd.DataFrame(results)
    if result_df.empty:
        print("\n未筛选出「成交量上涨动力强」的股票。")
        return
    result_df = result_df.sort_values("日涨幅%", ascending=False).reset_index(drop=True)

    print(f"\n=== 成交量上涨动力强（放量上涨）共 {len(result_df)} 只 ===\n")
    print(result_df.to_string(index=False))
    out_path = "成交量上涨动力强列表.csv"
    result_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n已保存: {out_path}")

    # 用类查看这些股票今日实时股价与涨跌幅
    viewer = VolumeStrongRealtimeViewer(csv_path=out_path)
    viewer.show_realtime()


if __name__ == "__main__":
    main()
    # 也可单独使用：加载已有 CSV 查看实时行情
    # viewer = VolumeStrongRealtimeViewer(csv_path="成交量上涨动力强列表.csv")
    # viewer.show_realtime()
    # 或只传代码：viewer = VolumeStrongRealtimeViewer(codes=["000002", "600519"])
    # df = viewer.get_realtime_quotes()
