# -*- coding: utf-8 -*-
"""
fred-relay/fetch.py  —— 在 GitHub Action 中运行
================================================
从 FRED 免费 CSV 端点拉取序列，写成 data/<SID>.csv（date,value 升序）。
无需 API key（fredgraph.csv 是公开端点）。

CSV 由沙箱侧从 raw.githubusercontent.com 拉取。
"""
import os, csv, urllib.request, urllib.parse

SERIES = ["UNRATE", "T10Y2Y", "VIXCLS", "IC4WSA", "PAYEMS", "SP500", "NASDAQCOM", "GDP",
          "MULTPL/SHILLER_PE"]  # 弈X SPX CAPE 采集(2026-12-25 添加)
CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)


def fetch_one(sid):
    """FRED CSV 端点 → [(date, value)]，跳过空值/点"""
    params = urllib.parse.urlencode({"id": sid})
    url = f"{CSV_URL}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "fred-relay/1.0"})
    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    lines = raw.strip().split("\n")
    rows = []
    for line in lines[1:]:  # 跳表头
        parts = line.split(",")
        if len(parts) == 2 and parts[1] not in (".", "", " "):
            try:
                rows.append((parts[0], parts[1]))
            except Exception:
                continue
    return rows


def main():
    total = 0
    for sid in SERIES:
        try:
            obs = fetch_one(sid)
        except Exception as e:
            print(f"  [WARN] {sid} 拉取失败: {e}")
            continue
        safe_sid = sid.replace("/", "-")  # 文件名不能含路径分隔符
        path = os.path.join(OUT, safe_sid + ".csv")
        n = 0
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "value"])
            for date, val in obs:
                w.writerow([date, val])
                n += 1
        print(f"  [OK] {sid}: {n} 行 -> data/{safe_sid}.csv")
        total += n
    print(f"完成：共写入 {total} 行。")


if __name__ == "__main__":
    main()
