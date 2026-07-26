#!/usr/bin/env python3
"""批量重命名文件 —— 接活场景 TOP 1（客户：电商美工、摄影师、行政）

用法：
    # 先预览（不改动任何文件，强烈建议先跑这个）
    python3 batch_rename.py ./照片 --prefix "2026春季_" --start 1 --ext .jpg

    # 确认没问题后加 --apply 真正执行
    python3 batch_rename.py ./照片 --prefix "2026春季_" --start 1 --ext .jpg --apply

    # 查找替换文件名里的字符
    python3 batch_rename.py ./文件 --replace "副本" "" --apply
"""
import argparse
import os
import sys
from pathlib import Path


def build_plan(folder: Path, args):
    """生成 [(旧路径, 新路径)] 的改名计划。"""
    files = sorted(p for p in folder.iterdir() if p.is_file())
    if args.ext:
        exts = {e.lower() if e.startswith(".") else "." + e.lower()
                for e in args.ext}
        files = [p for p in files if p.suffix.lower() in exts]

    plan = []
    counter = args.start
    for p in files:
        stem = p.stem
        if args.replace:
            stem = stem.replace(args.replace[0], args.replace[1])
        if args.prefix or args.number:
            num = f"{counter:0{args.digits}d}" if args.number else ""
            stem = f"{args.prefix}{num}{'' if args.number else stem}"
            counter += 1
        new_name = f"{stem}{p.suffix}"
        if new_name != p.name:
            plan.append((p, p.with_name(new_name)))
    return plan


def main():
    ap = argparse.ArgumentParser(description="批量重命名文件")
    ap.add_argument("folder", help="目标文件夹")
    ap.add_argument("--prefix", default="", help="文件名前缀")
    ap.add_argument("--number", action="store_true", help="用序号替代原文件名")
    ap.add_argument("--start", type=int, default=1, help="序号起始值")
    ap.add_argument("--digits", type=int, default=3, help="序号位数，默认 001")
    ap.add_argument("--ext", nargs="*", help="只处理这些扩展名，如 .jpg .png")
    ap.add_argument("--replace", nargs=2, metavar=("旧", "新"),
                    help="文件名查找替换")
    ap.add_argument("--apply", action="store_true",
                    help="真正执行；不加则只预览")
    args = ap.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        sys.exit(f"❌ 文件夹不存在：{folder}")

    plan = build_plan(folder, args)
    if not plan:
        print("没有需要改名的文件。")
        return

    # 冲突检查：避免覆盖已有文件
    targets = [new for _, new in plan]
    if len(set(targets)) != len(targets):
        sys.exit("❌ 新文件名有重复，已中止。请调整参数。")
    for new in targets:
        if new.exists() and new not in [old for old, _ in plan]:
            sys.exit(f"❌ 目标文件已存在：{new.name}，已中止。")

    print(f"{'【预览】' if not args.apply else '【执行】'} 共 {len(plan)} 个文件\n")
    for old, new in plan:
        print(f"  {old.name}  ->  {new.name}")
        if args.apply:
            os.rename(old, new)

    if args.apply:
        print(f"\n✅ 完成，已重命名 {len(plan)} 个文件。")
    else:
        print("\n👀 以上仅为预览。确认无误后，在命令末尾加 --apply 执行。")


if __name__ == "__main__":
    main()
