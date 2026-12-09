"""内置四六级词表：加载 CSV 并根据单词查询四级/六级频率星标（0-5）。"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Optional

from .paths import resource_path

VOCAB_FILE = resource_path("data/cet_vocab.csv")


class Vocabulary:
    """词表查询器。数据文件格式：word,cet4_star,cet6_star。"""

    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = Path(path) if path else VOCAB_FILE
        self._data: dict[str, tuple[int, int]] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            with open(self.path, encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    w = (row.get("word") or "").strip().lower()
                    if not w:
                        continue
                    try:
                        c4 = max(0, min(5, int(row.get("cet4_star") or 0)))
                        c6 = max(0, min(5, int(row.get("cet6_star") or 0)))
                    except (ValueError, TypeError):
                        c4 = c6 = 0
                    self._data[w] = (c4, c6)
        except OSError:
            pass

    @staticmethod
    def _candidates(word: str) -> list[str]:
        """生成可能的词形还原候选，用于提高命中率。"""
        w = word.strip().lower()
        cands = [w]
        # 简单规则还原
        if w.endswith("ies") and len(w) > 4:
            cands.append(w[:-3] + "y")
        if w.endswith("es") and len(w) > 3:
            cands.append(w[:-2])
        if w.endswith("s") and len(w) > 3:
            cands.append(w[:-1])
        if w.endswith("ing") and len(w) > 5:
            cands.append(w[:-3])
            cands.append(w[:-3] + "e")
            if len(w) > 6 and w[-4] == w[-5]:
                cands.append(w[:-4])
        if w.endswith("ed") and len(w) > 4:
            cands.append(w[:-2])
            cands.append(w[:-1])
            if len(w) > 5 and w[-3] == w[-4]:
                cands.append(w[:-3])
        if w.endswith("er") and len(w) > 4:
            cands.append(w[:-2])
            cands.append(w[:-1])
        if w.endswith("est") and len(w) > 5:
            cands.append(w[:-3])
            cands.append(w[:-2])
        # 去重保序
        seen = set()
        uniq = []
        for c in cands:
            if c and c not in seen:
                seen.add(c)
                uniq.append(c)
        return uniq

    def lookup(self, word: str) -> dict:
        """返回 {found, cet4_star, cet6_star}。"""
        for cand in self._candidates(word or ""):
            if cand in self._data:
                c4, c6 = self._data[cand]
                return {"found": True, "cet4_star": c4, "cet6_star": c6}
        return {"found": False, "cet4_star": 0, "cet6_star": 0}

    def __len__(self) -> int:
        return len(self._data)
