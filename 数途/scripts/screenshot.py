# -*- coding: utf-8 -*-
"""
给 Streamlit 应用截图（Playwright 真浏览器，能等到内容渲染完）。

用法：
    python screenshot.py                                  # 截首屏
    python screenshot.py 首屏.png                          # 指定输出
    python screenshot.py 需求侧.png 需求侧                   # 滚到某段文字再截
    python screenshot.py 页面.png 代表性岗位样本 http://127.0.0.1:8533
"""
from __future__ import annotations

import sys

from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else "screenshot.png"
ANCHOR = sys.argv[2] if len(sys.argv) > 2 else ""
URL = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:8533"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1600, "height": 1100})
    pg = ctx.new_page()
    pg.goto(URL, timeout=60000, wait_until="domcontentloaded")
    pg.wait_for_selector('[data-testid="stAppViewContainer"]', timeout=60000)
    pg.wait_for_timeout(9000)

    if ANCHOR:
        try:
            el = pg.get_by_text(ANCHOR, exact=False).first
            el.scroll_into_view_if_needed(timeout=15000)
            pg.evaluate("window.scrollBy(0, -120)")
            pg.wait_for_timeout(2000)
        except Exception as e:
            print("scroll warn:", str(e)[:80])

    pg.screenshot(path=OUT)
    print("saved", OUT)
    browser.close()
