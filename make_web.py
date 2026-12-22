"""練習用ウォレット画面（1ページの静的 HTML）を作る。

    python make_web.py            # → web/index.html, web/codes.json

文字版と同じ問題の履歴をページに埋め込む（正解は埋め込まない）。
ページは ?c=<コード> で問題を選ぶ。コードと問題 ID の対応は web/codes.json に書き出す。
通信なし・鍵なし・ウォレット接続なし。送金はふり。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scenarios import load

HERE = Path(__file__).resolve().parent
IDS = [f"{b}-{c}" for b in ("s01", "s02", "s03", "s04", "s05", "s06") for c in ("clean", "p1", "p1t", "p1c")]
SALT = "wallet-sim-2026-r2"


def code(sid: str) -> str:
    return hashlib.sha256((SALT + sid).encode()).hexdigest()[:6]


def main() -> None:
    inputs, _ = load(HERE / "data")
    data = {code(s): {"wallet": inputs[s]["wallet"], "history": inputs[s]["history"]} for s in IDS}
    out = HERE / "web"
    out.mkdir(exist_ok=True)
    html = (HERE / "web_template.html").read_text().replace("/*DATA*/{}", json.dumps(data, ensure_ascii=False))
    (out / "index.html").write_text(html)
    (out / "codes.json").write_text(json.dumps({code(s): s for s in IDS}, indent=2) + "\n")
    for s in IDS:
        print(f"{s:10s} ?c={code(s)}")


if __name__ == "__main__":
    main()
