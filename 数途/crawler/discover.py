# -*- coding: utf-8 -*-
"""用 Playwright 渲染页面，找出招聘公告栏目的真实入口。"""
from __future__ import annotations

import re
import sys

from playwright.sync_api import sync_playwright

SITES = {
    "武汉-人事考试院": "http://www.whptc.org/",
    "武汉-人社局": "http://rsj.wuhan.gov.cn/",
    "南京-人社局": "http://rsj.nanjing.gov.cn/",
    "南京-人事考试网": "http://www.njrsks.net/",
    "杭州-招聘公告": "https://hrss.hangzhou.gov.cn/col/col1229782005/index.html",
    "成都-事业单位招聘": "https://cdhrss.chengdu.gov.cn/cdrsj/c151971/sydwzp.shtml",
}


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/131.0.0.0 Safari/537.36"),
            locale="zh-CN",
        )
        for name, url in SITES.items():
            print(f"\n===== {name} =====")
            page = ctx.new_page()
            try:
                resp = page.goto(url, timeout=25000, wait_until="domcontentloaded")
                page.wait_for_timeout(2500)
                html = page.content()
                print(f"  status={resp.status if resp else '?'} len={len(html)}")
                anchors = page.eval_on_selector_all(
                    "a[href]",
                    "els => els.map(e => [e.href, (e.textContent||'').trim()])",
                )
                hit = [(h, t) for h, t in anchors
                       if t and 3 <= len(t) <= 60 and re.search(r"招聘|招考|公告", t)]
                print(f"  <a> 总数 {len(anchors)}，含关键词 {len(hit)}")
                for h, t in hit[:15]:
                    print(f"    {t[:40]:40s} {h[:90]}")
                if not hit:
                    print("  (未找到招聘类链接)")
            except Exception as e:
                print(f"  ERR {type(e).__name__}: {str(e)[:90]}")
            finally:
                page.close()
        browser.close()


if __name__ == "__main__":
    main()
