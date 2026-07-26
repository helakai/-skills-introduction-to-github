#!/usr/bin/env python3
"""按类型/日期自动整理杂乱文件夹 —— 接活场景 TOP 3（客户：任何桌面很乱的人）

用法：
    python3 file_organizer.py ~/Downloads              # 预览
    python3 file_organizer.py ~/Downloads --apply      # 按类型整理
    python3 file_organizer.py ~/Downloads --by date --apply   # 按年月整理
"""
import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "文档": {".pdf", ".doc", ".docx", ".txt", ".md", ".ppt", ".pptx", ".odt"},
    "表格": {".xls", ".xlsx", ".csv", ".numbers"},
    "视频": {".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv"},
    "音频": {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"},
    "压缩包": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "安装包": {".dmg", ".exe", ".pkg", ".apk", ".msi", ".deb"},
    "代码": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".go"},
}
EXT_MAP = {ext: name for name, exts in CATEGORIES.items() for ext in exts}


def target_dir(path: Path, mode: str) -> str:
    if mode == "date":
        mtime = datetime.fromtimestamp(path.stat().st_mtime)
        return mtime.strftime("%Y年/%m月")
    return EXT_MAP.get(path.suffix.lower(), "其他")


def unique_path(dest: Path) -> Path:
    """目标重名时自动加 (1)(2)，绝不覆盖客户文件。"""
    if not dest.exists():
        return dest
    i = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({i}){dest.suffix}")
        if not candidate.exists():
            return candidate
        i += 1


def main():
    ap = argparse.ArgumentParser(description="自动整理文件夹")
    ap.add_argument("folder", help="要整理的文件夹")
    ap.add_argument("--by", choices=["type", "date"], default="type",
                    help="整理方式：type=按类型（默认），date=按年月")
    ap.add_argument("--apply", action="store_true", help="真正执行；不加则预览")
    args = ap.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        sys.exit(f"❌ 文件夹不存在：{folder}")

    files = [p for p in folder.iterdir()
             if p.is_file() and not p.name.startswith(".")]
    if not files:
        print("文件夹里没有需要整理的文件。")
        return

    moves = []
    for p in files:
        sub = target_dir(p, args.by)
        moves.append((p, folder / sub / p.name))

    print(f"{'【预览】' if not args.apply else '【执行】'} 共 {len(moves)} 个文件\n")
    counts = {}
    for old, new in moves:
        sub = new.parent.name if args.by == "type" else str(
            new.parent.relative_to(folder))
        counts[sub] = counts.get(sub, 0) + 1
        if args.apply:
            new.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(old), str(unique_path(new)))

    for sub, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {sub:<16} {n:>4} 个文件")

    if args.apply:
        print(f"\n✅ 整理完成。")
    else:
        print("\n👀 以上仅为预览。确认无误后加 --apply 执行。")


if __name__ == "__main__":
    main()
