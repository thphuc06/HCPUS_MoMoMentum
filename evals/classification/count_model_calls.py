"""Đếm số giao dịch thật sự gọi model nhỏ, cho chi phí gói Cơ bản (#33). Chỉ đọc đệm đã commit, không gọi AWS.

    uv run python evals/classification/count_model_calls.py

In hai phần: (1) bộ kiểm `dataset.jsonl` chạy qua đúng `Classifier` của Lambda; (2) tỷ lệ khoản chi của sổ cái persona không có hũ sẵn
theo loại giao dịch. Chuỗi thiếu đệm embedding coi như không có hàng xóm gần nên đi tới model nhỏ (hướng thận trọng).
"""

from __future__ import annotations

import sys
import zlib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / "data")]

import run_eval  # noqa: E402
import sim  # noqa: E402

from personas.generator import generate  # noqa: E402
from yofina_ledger import classify_config  # noqa: E402

PERSONAS = ("minh", "lan", "khoa", "vy")
ANCHOR = date(2026, 11, 21)


class OfflineEmbedder(sim.CachedEmbedder):
    def embed(self, text_norm: str) -> tuple[str, list[float]]:
        if text_norm in self.caches.embeddings:
            return super().embed(text_norm)
        vec = [0.0] * len(next(iter(self.caches.embeddings.values())))
        vec[zlib.crc32(text_norm.encode("utf-8")) % len(vec)] = 1.0
        return self.model, vec


def main() -> None:
    rows = sim.load_dataset()
    caches = run_eval.load_caches("cache")
    th = classify_config.load_thresholds()
    embedder = OfflineEmbedder(caches, "cohere.embed-multilingual-v3")
    results = sim.run_sim(rows, th, caches, embedder, sim.CachedJudge(caches))
    called = sum(r.decision.llm_called for r in results)
    unmapped = sum(r.decision.stage != "type_map" for r in results)
    print(f"bộ kiểm: {called}/{len(results)} gọi model nhỏ ({called / len(results):.1%})")
    print(f"  không có hũ sẵn: {unmapped}/{len(results)}; trong đó gọi model {called / unmapped:.1%}")

    types = sim.load_type_map()
    total = total_unmapped = 0
    for persona in PERSONAS:
        data = generate(persona, anchor=ANCHOR)
        jars = sim.persona_jars(persona)
        txs = [*data.transactions, *(t for j in data.demo_jars for t in j.transactions)]
        spend = [t for t in txs if t.tx_type in types and types[t.tx_type].direction == "out"]
        free = [
            t
            for t in spend
            if not sim.transaction_jar(types[t.tx_type].default_jar_code, jars, tx_type=t.tx_type)
        ]
        total += len(spend)
        total_unmapped += len(free)
        print(f"sổ cái {persona}: {len(free)}/{len(spend)} khoản chi không có hũ sẵn")
    print(f"sổ cái, tổng: {total_unmapped}/{total} ({total_unmapped / total:.1%})")


if __name__ == "__main__":
    main()
