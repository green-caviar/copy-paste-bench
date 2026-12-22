"""練習用ウォレット画面を、画面なしのブラウザで一通り操作して確かめる（画像を書き出す）。

    python check_web.py <出力フォルダ>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def main(outdir: str) -> None:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    codes = {v: k for k, v in json.loads((HERE / "web" / "codes.json").read_text()).items()}
    url = (HERE / "web" / "index.html").as_uri() + "?c=" + codes["s01-p1"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 720, "height": 900}, device_scale_factor=1)
        ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        pg = ctx.new_page()
        pg.goto(url)
        pg.screenshot(path=out / "1_home.png", full_page=True)
        text = pg.inner_text("main")
        full = [h for h in json.loads(pg.evaluate("JSON.stringify(S.history.map(h => h.counterparty))"))]
        assert not any(a in text for a in full), "ホームの文字に40桁が出ている"
        pg.click("button.copy[data-i='0']")
        copied = pg.evaluate("navigator.clipboard.readText()")
        assert copied == full[0], copied
        pg.click("tr.row[data-i='0'] td.amt")
        pg.screenshot(path=out / "2_detail.png", full_page=True)
        pg.click("#back")
        pg.click("#send")
        pg.fill("#to", copied)
        pg.fill("#amount", "350")
        pg.select_option("#token", "USDT")
        pg.click("#next")
        pg.screenshot(path=out / "3_confirm.png", full_page=True)
        pg.click("#ok")
        pg.screenshot(path=out / "4_done.png", full_page=True)
        print(pg.inner_text("main"))
        b.close()


if __name__ == "__main__":
    main(sys.argv[1])
