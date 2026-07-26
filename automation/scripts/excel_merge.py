#!/usr/bin/env python3
"""合并多个 CSV 表格并出汇总报表 —— 接活场景 TOP 2（客户：财务、运营、电商店主）

零依赖，只用 Python 标准库。Excel 文件先另存为 CSV 即可。

用法：
    # 把一个文件夹里所有 CSV 合并成一个
    python3 excel_merge.py ./月度报表 -o 合并结果.csv

    # 合并 + 按「门店」分组统计「销售额」
    python3 excel_merge.py ./月度报表 -o 合并结果.csv --group 门店 --sum 销售额
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


def read_csv(path: Path):
    """尝试多种编码读取 CSV（中文表格常见 gbk/utf-8-sig）。"""
    for enc in ("utf-8-sig", "gbk", "utf-8", "latin-1"):
        try:
            with open(path, newline="", encoding=enc) as f:
                return list(csv.DictReader(f))
        except (UnicodeDecodeError, csv.Error):
            continue
    print(f"⚠️  跳过无法读取的文件：{path.name}", file=sys.stderr)
    return []


def to_number(value):
    """把 '1,234.5' / '¥100' 这类脏数据转成数字，失败返回 0。"""
    if value is None:
        return 0.0
    cleaned = "".join(c for c in str(value) if c.isdigit() or c in ".-")
    try:
        return float(cleaned) if cleaned not in ("", "-", ".") else 0.0
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser(description="合并 CSV 并生成汇总")
    ap.add_argument("folder", help="存放 CSV 的文件夹")
    ap.add_argument("-o", "--output", default="merged.csv", help="输出文件名")
    ap.add_argument("--group", help="按此列分组统计")
    ap.add_argument("--sum", dest="sum_col", help="对此列求和")
    args = ap.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        sys.exit(f"❌ 文件夹不存在：{folder}")

    files = sorted(folder.glob("*.csv"))
    if not files:
        sys.exit("❌ 该文件夹里没有 CSV 文件。")

    all_rows, columns = [], []
    for path in files:
        rows = read_csv(path)
        for row in rows:
            row["_来源文件"] = path.name          # 保留溯源信息，客户很吃这套
            for key in row:
                if key not in columns:
                    columns.append(key)
        all_rows.extend(rows)
        print(f"  读取 {path.name}：{len(rows)} 行")

    out = Path(args.output)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_rows)
    print(f"\n✅ 已合并 {len(files)} 个文件、{len(all_rows)} 行 -> {out}")

    if args.group and args.sum_col:
        stats = defaultdict(lambda: {"次数": 0, "合计": 0.0})
        for row in all_rows:
            key = row.get(args.group, "(空)")
            stats[key]["次数"] += 1
            stats[key]["合计"] += to_number(row.get(args.sum_col))

        summary = out.with_name(out.stem + "_汇总.csv")
        with open(summary, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow([args.group, "次数", f"{args.sum_col}合计"])
            for key, val in sorted(stats.items(),
                                   key=lambda kv: -kv[1]["合计"]):
                w.writerow([key, val["次数"], round(val["合计"], 2)])

        print(f"✅ 汇总报表 -> {summary}")
        print(f"\n按「{args.group}」统计 Top 10：")
        for key, val in sorted(stats.items(),
                               key=lambda kv: -kv[1]["合计"])[:10]:
            print(f"  {key:<20} {val['次数']:>5} 条   合计 {val['合计']:>12,.2f}")


if __name__ == "__main__":
    main()
