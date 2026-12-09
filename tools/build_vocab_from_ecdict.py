"""基于 ECDICT 生成「真实语料词频」的四六级星标词表（可选工具）。

前置：下载 ECDICT 的 ecdict.csv（MIT License, © skywind3000），放在 data/ecdict.csv，
或通过命令行参数指定路径。

用法：
    python tools/build_vocab_from_ecdict.py [path/to/ecdict.csv]

输出：data/cet_vocab.csv（word, cet4_star, cet6_star），格式与内置词表一致，可直接替换。

星标规则：依据当代语料库词频排名 frq（缺失时退回 bnc），排名越靠前星级越高。
    frq 1–3000       -> 5 星
    3000–6000        -> 4 星
    6000–12000       -> 3 星
    12000–25000      -> 2 星
    > 25000 或无数据  -> 1 星
tag 含 cet4 则写入四级星标；含 cet6 则写入六级星标。
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = BASE_DIR / "data" / "cet_vocab.csv"


def rank_to_star(rank: int) -> int:
    if rank <= 0:
        return 1
    if rank <= 3000:
        return 5
    if rank <= 6000:
        return 4
    if rank <= 12000:
        return 3
    if rank <= 25000:
        return 2
    return 1


def to_int(value: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def build(ecdict_path: Path) -> int:
    if not ecdict_path.exists():
        raise SystemExit(f"未找到 ECDICT 文件：{ecdict_path}\n请先下载 ecdict.csv 后重试。")

    csv.field_size_limit(10 ** 7)
    rows: dict[str, tuple[int, int]] = {}

    with open(ecdict_path, encoding="utf-8", newline="", errors="replace") as f:
        reader = csv.DictReader(f)
        for r in reader:
            tag = (r.get("tag") or "").lower()
            has4 = "cet4" in tag
            has6 = "cet6" in tag
            if not has4 and not has6:
                continue
            word = (r.get("word") or "").strip().lower()
            if not word or not word.replace("-", "").replace("'", "").isalpha():
                continue
            rank = to_int(r.get("frq")) or to_int(r.get("bnc"))
            star = rank_to_star(rank)
            c4 = star if has4 else 0
            c6 = star if has6 else 0
            rows[word] = (c4, c6)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["word", "cet4_star", "cet6_star"])
        for w in sorted(rows):
            c4, c6 = rows[w]
            writer.writerow([w, c4, c6])

    print(f"written {len(rows)} words -> {OUT_FILE}")
    return len(rows)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE_DIR / "data" / "ecdict.csv"
    build(path)
