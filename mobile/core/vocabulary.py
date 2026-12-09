"""移动端四六级词表查询（读取随包分发的 data/cet_vocab.csv）。"""

from __future__ import annotations

import csv
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT = os.path.join(os.path.dirname(_HERE), "data", "cet_vocab.csv")


class Vocabulary:
    def __init__(self, path: str | None = None) -> None:
        self.path = path or _DEFAULT
        self._data: dict[str, tuple[int, int]] = {}
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8", newline="") as f:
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
        w = word.strip().lower()
        cands = [w]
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
        seen: set[str] = set()
        uniq: list[str] = []
        for c in cands:
            if c and c not in seen:
                seen.add(c)
                uniq.append(c)
        return uniq

    def lookup(self, word: str) -> dict:
        for cand in self._candidates(word or ""):
            if cand in self._data:
                c4, c6 = self._data[cand]
                return {"found": True, "cet4_star": c4, "cet6_star": c6}
        return {"found": False, "cet4_star": 0, "cet6_star": 0}

    def all_words(self, limit: int = 0) -> list[str]:
        words = sorted(self._data)
        return words[:limit] if limit else words

    def __len__(self) -> int:
        return len(self._data)
