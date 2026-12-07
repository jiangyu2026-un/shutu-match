# -*- coding: utf-8 -*-
"""
人社局事业单位招聘公告采集器
==============================
列表页 -> 详情页 -> 附件（xls/xlsx/pdf） -> 结构化岗位行 -> CSV

设计要点：
  · 每个城市一段配置，新增城市只加配置不改编排逻辑
  · 岗位明细通常在附件表格里，正文只有概述，所以附件解析是核心
  · 列名各城市不同，用关键词模糊匹配表头
  · 默认串行 + 1.2s 间隔，不并发、不绕验证码

用法：
    python crawl_jobs.py --cities 上海 深圳 --pages 2
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup
from urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "data"
RAW_DIR = OUT_DIR / "raw_attachments"
CSV_OUT = OUT_DIR / "crawled_jobs.csv"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"}
SLEEP = 1.2
TIMEOUT = 20

# 浏览器全局单例：多次启动 Playwright 在同一线程会互相冲突
_PW: dict = {"pw": None, "browser": None, "ctx": None}


def _browser_ctx():
    if _PW["ctx"] is None:
        from playwright.sync_api import sync_playwright
        _PW["pw"] = sync_playwright().start()
        _PW["browser"] = _PW["pw"].chromium.launch(headless=True)
        _PW["ctx"] = _PW["browser"].new_context(user_agent=UA, locale="zh-CN")
    return _PW["ctx"]


def _shutdown_browser() -> None:
    try:
        if _PW["browser"] is not None:
            _PW["browser"].close()
        if _PW["pw"] is not None:
            _PW["pw"].stop()
    except Exception:
        pass
    _PW.update({"pw": None, "browser": None, "ctx": None})

# ---------------------------------------------------------------- 城市配置
CITY_CFG = {
    "上海": {
        "base": "https://rsj.sh.gov.cn",
        "lists": ["https://rsj.sh.gov.cn/tzpgg_17408/index.html",
                  "https://rsj.sh.gov.cn/tzpgg_17408/index_{n}.html"],
        "detail_ok": r"/tzpgg_17408/\d+/t\d+_\d+\.html$",
    },
    "深圳": {
        "base": "http://hrss.sz.gov.cn",
        "lists": ["http://hrss.sz.gov.cn/gzryzk/index.html",
                  "http://hrss.sz.gov.cn/gzryzk/index_{n}.html"],
        "detail_ok": r"/gzryzk/content/post_\d+\.html$",
    },
    "广州": {
        "base": "https://rsj.gz.gov.cn",
        "lists": ["https://rsj.gz.gov.cn/ywzt/rszdgg/sydwgkzp/sydwzpgg/index.html",
                  "https://rsj.gz.gov.cn/ywzt/rszdgg/sydwgkzp/sydwzpgg/index_{n}.html"],
        "detail_ok": None,          # 广州转发到各单位外站，接受任意 http 链接
        "external": True,
    },
    "杭州": {
        "base": "https://hrss.hangzhou.gov.cn",
        "lists": ["https://hrss.hangzhou.gov.cn/col/col1229782005/index.html"],
        "detail_ok": r"/col/col1229782005/art/\d+/art_[0-9a-f]+\.html$",
        "render": True,
    },
    "南京": {
        "base": "http://rsj.nanjing.gov.cn",
        "lists": ["http://rsj.nanjing.gov.cn/"],
        "detail_ok": r"/njsrlzyhshbzj/\d+/t\d+_\d+\.html$",
        "render": True,
    },
}

ATT_EXT = (".xls", ".xlsx", ".pdf", ".doc", ".docx")
DATE_RE = re.compile(r"(20\d{2})[-年/.](\d{1,2})[-月/.](\d{1,2})")
SKIP_TITLES = {"招聘公告", "事业单位招聘公告", "事业单位公开招聘", "公职人员招考"}
# 录用结果类公告不是岗位需求，直接跳过
SKIP_WORDS = ("拟聘", "公示", "结果", "递补", "体检", "考察", "资格复审")

COL_PATTERNS = {
    "岗位名称": ["岗位名称", "招聘岗位", "岗位", "职位名称", "职位"],
    "招聘单位": ["招聘单位", "用人单位", "单位名称", "主管单位", "单位"],
    "招聘人数": ["招聘人数", "招聘计划", "职数", "人数", "名额", "计划数"],
    "学历要求": ["学历要求", "学历", "学位"],
    "专业要求": ["专业要求", "所学专业", "专业"],
}


def norm_date(text: str) -> str:
    m = DATE_RE.search(text or "")
    if not m:
        return ""
    y, mo, d = (int(x) for x in m.groups())
    return f"{y:04d}-{mo:02d}-{d:02d}"


def unit_from_title(title: str) -> str:
    """单位名兜底：从公告标题里截出招聘主体。

    "南京市教育系统部分事业单位2026年12月公开招聘教师公告" -> "南京市教育系统部分事业单位"
    """
    t = re.sub(r"^关于", "", title or "").strip()
    m = re.match(
        r"(.+?)(?:20\d{2}年?)?(?:第[一二三四五六七八九十\d]+批)?"
        r"(?:工作人员|教职工|教师|人才|专业技术人员|专技人员)?"
        r"(?:公开)?(?:招聘|招录|引进|选聘)", t)
    if m:
        s = m.group(1).strip(" 　·-")
        return s if 2 <= len(s) <= 30 else ""
    return ""


class Crawler:
    def __init__(self, render: bool = False) -> None:
        self.s = requests.Session()
        self.s.headers.update(HEADERS)
        self.seen_urls: set[str] = set()
        self.render = render
        self._pw = None
        self._browser = None
        self._ctx = None

    # ---------------- 取页面（可选浏览器渲染）
    def _ensure_browser(self) -> None:
        _browser_ctx()

    def html_of(self, url: str, wait_ms: int = 2000) -> str:
        """render=True 的站点用 Chromium 渲染后再取 HTML（JS 站 / 轻量反爬）。"""
        if self.render:
            try:
                ctx = _browser_ctx()
                page = ctx.new_page()
                try:
                    page.goto(url, timeout=30000, wait_until="domcontentloaded")
                    page.wait_for_timeout(wait_ms)
                    return page.content()
                finally:
                    page.close()
            except Exception as e:
                print(f"    [warn] render {url} -> {type(e).__name__}: {str(e)[:70]}")
                return ""
        r = self.get(url)
        return r.text if r else ""

    def close(self) -> None:
        """浏览器是全局单例，由 main() 统一关闭；这里不做动作。"""
        return

    def get(self, url: str) -> requests.Response | None:
        try:
            r = self.s.get(url, timeout=TIMEOUT)
            r.raise_for_status()
        except requests.exceptions.SSLError:
            # 部分政府站证书链有问题：退回 http 再试一次
            try:
                r = self.s.get(url.replace("https://", "http://", 1),
                               timeout=TIMEOUT, verify=False)
                r.raise_for_status()
            except Exception as e:
                print(f"    [warn] {url} -> {type(e).__name__}: {str(e)[:70]}")
                return None
        except Exception as e:
            print(f"    [warn] {url} -> {type(e).__name__}: {str(e)[:70]}")
            return None
        if not r.encoding or r.encoding.lower() == "iso-8859-1":
            r.encoding = r.apparent_encoding or "utf-8"
        return r

    # ---------------- 列表页
    def list_items(self, cfg: dict, pages: int) -> list[dict]:
        base = cfg["base"]
        out: list[dict] = []
        url = cfg["lists"][0]
        visited: set[str] = set()
        for _ in range(pages):
            if not url or url in visited:
                break
            visited.add(url)
            html = self.html_of(url)
            if not html:
                break
            soup = BeautifulSoup(html, "lxml")
            for a in soup.find_all("a", href=True):
                title = a.get_text(strip=True)
                href = a["href"].strip()
                if len(title) < 8 or title in SKIP_TITLES:
                    continue
                if "招聘" not in title and "招录" not in title:
                    continue
                if any(w in title for w in SKIP_WORDS):
                    continue
                full = urljoin(base, href)
                if not full.startswith("http"):
                    continue
                if cfg.get("detail_ok"):
                    if not re.search(cfg["detail_ok"], full):
                        continue
                elif not cfg.get("external"):
                    continue
                parent_text = a.find_parent(["li", "tr", "div", "p"])
                date = norm_date(parent_text.get_text(" ", strip=True)
                                 if parent_text else "")
                out.append({"title": title, "url": full, "date": date})

            # 跟随"下一页"（各站页码规则不同，直接找链接最稳）
            nxt = ""
            for a in soup.find_all("a", href=True):
                t = a.get_text(strip=True)
                if t in ("下一页", "下页", "下一頁", "后一页") or "下一页" in t:
                    nxt = urljoin(url, a["href"].strip())
                    break
            if not nxt:
                break
            url = nxt
            time.sleep(SLEEP)
        # 去重
        uniq, seen = [], set()
        for it in out:
            if it["url"] in seen:
                continue
            seen.add(it["url"])
            uniq.append(it)
        return uniq

    # ---------------- 详情页
    def detail(self, item: dict) -> dict:
        html = self.html_of(item["url"])
        if not html:
            return {}
        soup = BeautifulSoup(html, "lxml")
        text = soup.get_text("\n", strip=True)
        date = item["date"] or norm_date(text)

        atts = []
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            low = href.lower().split("?")[0]
            if low.endswith(ATT_EXT):
                atts.append(urljoin(item["url"], href))

        # 从正文里捞"单位名 + 招聘 N 名"这类概述（附件缺失时的兜底）
        unit = ""
        m = re.search(r"([\u4e00-\u9fa5（）()]{4,30}?)(?:现|决定|拟)?面向社会公开招聘", text)
        if m:
            unit = m.group(1).strip()

        return {"text": text, "date": date, "atts": atts, "unit": unit,
                "tables": self._rows_from_html_tables(soup)}

    # ---------------- 附件
    def fetch_attach(self, url: str, city: str) -> bytes | None:
        r = self.get(url)
        if r is None:
            return None
        data = r.content
        if len(data) < 500:
            return None
        tag = hashlib.md5(url.encode()).hexdigest()[:10]
        ext = Path(urlparse(url).path).suffix.lower() or ".bin"
        d = RAW_DIR / city
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{tag}{ext}").write_bytes(data)
        return data

    def parse_attach(self, data: bytes, url: str) -> list[dict]:
        ext = Path(urlparse(url).path).suffix.lower()
        try:
            if ext in (".xls", ".xlsx"):
                return self._parse_excel(data)
            if ext == ".pdf":
                return self._parse_pdf(data)
            if ext in (".docx", ".doc"):
                return self._parse_docx(data)
        except Exception as e:
            print(f"      [warn] 附件解析失败 {ext}: {type(e).__name__}")
        return []

    def _parse_excel(self, data: bytes) -> list[dict]:
        engine = "xlrd" if data[:4] == b"\xd0\xcf\x11\xe0" else "openpyxl"
        sheets = pd.read_excel(io.BytesIO(data), sheet_name=None,
                               header=None, engine=engine)
        rows: list[dict] = []
        for _, df in sheets.items():
            rows.extend(self._rows_from_frame(df))
        return rows

    def _parse_pdf(self, data: bytes) -> list[dict]:
        import pymupdf
        doc = pymupdf.open(stream=data, filetype="pdf")
        lines = []
        for p in doc:
            lines.extend(p.get_text().split("\n"))
        doc.close()
        rows = []
        for ln in lines:
            m = re.match(r"^(.{4,30}?)\s{2,}(.{2,40}?)\s+(\d+)\s*$", ln.strip())
            if m and ("教师" in m.group(1) or "岗" in m.group(1)):
                rows.append({"岗位名称": m.group(1).strip(),
                             "专业要求": m.group(2).strip(),
                             "招聘人数": m.group(3)})
        return rows

    def _rows_from_frame(self, df: pd.DataFrame) -> list[dict]:
        """在一个 sheet 里找表头行，再按列名抽数据。

        注意：表头单元格里常有换行（"招聘\\n人数"），必须先把空白去掉再匹配，
        否则关键词对不上，整张表会被判成"没有表头"。
        """
        def clean(x) -> str:
            return re.sub(r"\s+", "", str(x))

        header_idx, colmap = None, {}
        for i in range(min(len(df), 15)):
            cells = [clean(x) for x in df.iloc[i].tolist()]
            hit = {}
            for k, keys in COL_PATTERNS.items():
                hit[k] = None
                for j, c in enumerate(cells):
                    if any(key in c for key in keys):
                        hit[k] = j
                        break
            score = sum(1 for v in hit.values() if v is not None)
            if score >= 3 and hit.get("岗位名称") is not None:
                header_idx, colmap = i, hit
                break
        if header_idx is None:
            return []

        rows = []
        for i in range(header_idx + 1, len(df)):
            rec = {}
            for k, j in colmap.items():
                if j is None or j >= df.shape[1]:
                    continue
                v = df.iloc[i, j]
                if pd.isna(v):
                    continue
                s = re.sub(r"\s+", " ", str(v)).strip()
                if s and s.lower() != "nan":
                    rec[k] = s
            name = rec.get("岗位名称", "")
            if not name or len(name) < 2:
                continue
            if any(w in name for w in ("说明", "备注", "合计", "小计")):
                continue
            rows.append(rec)
        return rows

    def _parse_docx(self, data: bytes) -> list[dict]:
        import docx
        doc = docx.Document(io.BytesIO(data))
        rows: list[dict] = []
        for tb in doc.tables:
            grid = [[c.text for c in row.cells] for row in tb.rows]
            if not grid:
                continue
            rows.extend(self._rows_from_frame(pd.DataFrame(grid)))
        return rows

    def _rows_from_text(self, text: str) -> list[dict]:
        """附件缺失时的兜底：从正文里抽「岗位 + 人数」。

        常见写法：
            （一）医师岗位，职数38名；
            （二）医技岗位，职数3名；
            招聘小学语文教师2名
        """
        rows: list[dict] = []
        pats = [
            r"([\u4e00-\u9fa5]{2,12}岗(?:位)?)\s*[，,、：:]?\s*职数\s*(\d+)\s*[名人]",
            r"([\u4e00-\u9fa5]{2,12}岗(?:位)?)\s*[，,、：:]?\s*(\d+)\s*[名人]",
            r"招聘\s*([\u4e00-\u9fa5]{2,12}(?:教师|人员|岗|岗位))\s*(\d+)\s*[名人]",
        ]
        for pat in pats:
            for m in re.finditer(pat, text):
                name, n = m.group(1).strip(), m.group(2)
                if name in ("岗位", "人员", "以上岗位"):
                    continue
                rows.append({"岗位名称": name, "招聘人数": n})
        # 去重（同名取第一条）
        seen, uniq = set(), []
        for r in rows:
            k = re.sub(r"\s+", "", r["岗位名称"])
            if k in seen:
                continue
            seen.add(k)
            uniq.append(r)
        return uniq

    def _rows_from_html_tables(self, soup) -> list[dict]:
        """有些公告的岗位表直接是网页里的 <table>，没有附件。"""
        rows: list[dict] = []
        for tb in soup.find_all("table"):
            grid = []
            for tr in tb.find_all("tr"):
                cells = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"])]
                if cells:
                    grid.append(cells)
            if len(grid) >= 2:
                rows.extend(self._rows_from_frame(pd.DataFrame(grid)))
        return rows


def crawl_city(city: str, pages: int, limit: int) -> pd.DataFrame:
    cfg = CITY_CFG[city]
    cr = Crawler(render=cfg.get("render", False))
    print(f"\n=== {city} ===")
    items = cr.list_items(cfg, pages)
    print(f"  列表页拿到 {len(items)} 条公告")
    items = items[:limit]

    records: list[dict] = []
    for n, it in enumerate(items, 1):
        print(f"  [{n}/{len(items)}] {it['title'][:34]}")
        det = cr.detail(it)
        if not det:
            continue

        def add(row: dict, src: str) -> None:
            row.update({
                "城市": city,
                "发布日期": det["date"],
                "notice_url": it["url"],
                "原文标题": it["title"],
                "来源": src,
            })
            if not row.get("招聘单位"):
                row["招聘单位"] = det["unit"] or unit_from_title(it["title"])
            records.append(row)

        got, how = 0, ""
        # 一级：附件表格
        for url in det["atts"][:3]:
            data = cr.fetch_attach(url, city)
            if not data:
                continue
            ext = Path(urlparse(url).path).suffix.lower().lstrip(".")
            for row in cr.parse_attach(data, url):
                add(row, ext)
                got += 1
            if got:
                how = f"附件({ext})"
                break
        # 二级：网页内嵌表格
        if got == 0:
            for row in det.get("tables", []):
                add(row, "html-table")
                got += 1
            if got:
                how = "网页表格"
        # 三级：正文正则
        if got == 0:
            for row in cr._rows_from_text(det["text"]):
                add(row, "text-regex")
                got += 1
            if got:
                how = "正文抽取"

        print(f"       附件 {len(det['atts'])} 个，抽出岗位 {got} 条 {how}")
        time.sleep(SLEEP)

    cr.close()
    df = pd.DataFrame(records)
    print(f"  {city} 合计 {len(df)} 条岗位")
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="+",
                    default=["上海", "深圳", "广州"])
    ap.add_argument("--pages", type=int, default=2, help="每个城市翻几页")
    ap.add_argument("--limit", type=int, default=15, help="每页最多处理几条公告")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = []
    for c in args.cities:
        if c not in CITY_CFG:
            print(f"[skip] {c}：暂未配置")
            continue
        try:
            frames.append(crawl_city(c, args.pages, args.limit))
        except Exception as e:
            print(f"[error] {c}: {type(e).__name__}: {e}")
    _shutdown_browser()

    frames = [f for f in frames if not f.empty]
    _shutdown_browser()
    if not frames:
        print("没有抓到数据")
        return

    df = pd.concat(frames, ignore_index=True)
    cols = ["城市", "岗位名称", "招聘单位", "专业要求", "学历要求",
            "招聘人数", "发布日期", "notice_url", "原文标题", "来源"]
    df = df.reindex(columns=cols)
    df = df.drop_duplicates(subset=["城市", "岗位名称", "招聘单位", "notice_url"])

    # 增量追加：保留历史抓取结果，不覆盖
    if CSV_OUT.exists():
        old = pd.read_csv(CSV_OUT, encoding="utf-8-sig")
        before = len(old)
        df = pd.concat([old.reindex(columns=cols), df], ignore_index=True)
        df = df.drop_duplicates(subset=["城市", "岗位名称", "招聘单位", "notice_url"])
        print(f"\n[累计] 历史 {before} 条 + 本次新增 -> {len(df)} 条")

    df.to_csv(CSV_OUT, index=False, encoding="utf-8-sig")

    print(f"\n[ok] 写入 {CSV_OUT}")
    print(f"     共 {len(df)} 条岗位，覆盖 {df['城市'].nunique()} 个城市")
    print(df["城市"].value_counts().to_string())


if __name__ == "__main__":
    sys.exit(main())
