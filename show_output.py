# -*- coding: utf-8 -*-
"""
实验5 辅助脚本：查看 output 目录下 CSV 文件的记录数、字段与部分样例，
用于验证 Scrapy 爬虫 + Pipeline 的采集与存储结果。

运行方式（在 lab5-scrapy 目录下）：python show_output.py
"""
import csv
import unicodedata
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "output"


def text_width(text):
    """中文等全角字符占 2 格，其余占 1 格。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
               for ch in str(text))


def pad(text, width, align="left"):
    text = str(text)
    spaces = " " * max(0, width - text_width(text))
    return spaces + text if align == "right" else text + spaces


def load_csv(filename):
    with open(OUTPUT / filename, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def show_fangke(limit=8):
    rows = load_csv("fangke.csv")
    print("=" * 96)
    print(f"案例1 贝壳网房源信息：output/fangke.csv（共 {len(rows)} 条记录）")
    print("-" * 96)
    print("字段：house（楼盘名称）、address（楼盘地址）、price（房价）")
    print(f"\n前 {limit} 条记录预览：")
    print(f"{pad('id', 5)}{pad('楼盘名称', 24)}{pad('楼盘地址', 42)}房价")
    print("-" * 96)
    for i, r in enumerate(rows[:limit], 1):
        address = r["address"] if text_width(r["address"]) <= 40 else r["address"][:18] + "…"
        print(f"{pad(i, 5)}{pad(r['house'], 24)}{pad(address, 42)}{r['price']}")
    pending = sum(1 for r in rows if r["price"] == "价格待定")
    districts = Counter(r["address"].split("/")[0] for r in rows)
    top = "、".join(f"{d} {c} 条" for d, c in districts.most_common(5))
    print(f"\n统计：共 {len(rows)} 个楼盘，其中价格待定 {pending} 条")
    print(f"区域分布前 5：{top}。")


def show_tangshi(limit=8):
    rows = load_csv("tangshi.csv")
    print("\n" + "=" * 96)
    print(f"案例2 古诗文网唐诗三百首：output/tangshi.csv（共 {len(rows)} 条记录）")
    print("-" * 96)
    print("字段：name（诗名）、author（作者）、content（诗文正文）")
    print(f"\n前 {limit} 首唐诗预览：")
    print(f"{pad('id', 5)}{pad('诗名', 18)}{pad('作者', 10)}诗文")
    print("-" * 96)
    for i, r in enumerate(rows[:limit], 1):
        content = r["content"] if len(r["content"]) <= 30 else r["content"][:30] + "…"
        print(f"{pad(i, 5)}{pad(r['name'], 18)}{pad(r['author'], 10)}{content}")
    authors = {r["author"] for r in rows}
    empty = sum(1 for r in rows if not (r["name"] and r["author"] and r["content"]))
    print(f"\n统计：共 {len(rows)} 首唐诗，涉及 {len(authors)} 位作者；诗名/作者/正文空值记录 {empty} 条。")


if __name__ == "__main__":
    show_fangke()
    show_tangshi()
