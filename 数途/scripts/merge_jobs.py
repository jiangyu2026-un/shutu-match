# -*- coding: utf-8 -*-
"""把新爬取的岗位并入 app 使用的 jobs_tri_city.csv。"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
MAIN = DATA / "jobs_tri_city.csv"

_CRAWLER = BASE / "crawler" / "data" / "crawled_jobs.csv"
NEW = _CRAWLER if _CRAWLER.exists() else DATA / "crawled_jobs.csv"
BAK = DATA / "backup" / "jobs_tri_city_backup.csv"

DIR_RULES = [
    ("教学/教师", r"教师|教学|教研|讲师|教练|班主任|辅导员|课程|实训"),
    ("数据/算法/AI", r"数据|算法|人工智能|机器学习|大数据|软件|计算机|信息化|智能"),
    ("统计/审计", r"统计|审计|会计|财务|核算|精算|风控|预算"),
    ("科研", r"科研|研究|研究员|课题|实验|学术"),
    ("管理/行政", r"管理|行政|人事|综合|文秘|科员|服务|保障|秘书"),
]

MATH_RE = re.compile(r"数学|数理|概率|运筹|计算数学|应用统计")
REL_RE = re.compile(r"统计|数据|计算机|软件|信息|金融|经济|量化|人工智能|大数据")


def tag_direction(row: pd.Series) -> str:
    text = " ".join(str(row.get(k) or "") for k in
                    ("岗位名称", "招聘单位", "专业要求"))
    for name, pat in DIR_RULES:
        if re.search(pat, text):
            return name
    return "其他"


def tag_match(row: pd.Series) -> str | None:
    major = str(row.get("专业要求") or "")
    name = str(row.get("岗位名称") or "")
    if MATH_RE.search(major) or MATH_RE.search(name):
        return "核心：数学"
    if REL_RE.search(major):
        return "相关：统计/数据"
    return None          # 与数学无关，丢弃


def main() -> None:
    main_df = pd.read_csv(MAIN, encoding="utf-8-sig")
    new_df = pd.read_csv(NEW, encoding="utf-8-sig")

    print(f"原数据 {len(main_df)} 条，城市 {main_df['城市'].nunique()} 个")
    print(f"新爬取 {len(new_df)} 条，城市 {new_df['城市'].nunique()} 个")

    new_df["方向"] = new_df.apply(tag_direction, axis=1)
    new_df["匹配类型"] = new_df.apply(tag_match, axis=1)

    kept = new_df[new_df["匹配类型"].notna()].copy()
    dropped = len(new_df) - len(kept)
    print(f"\n打标结果：保留 {len(kept)} 条，丢弃与数学无关 {dropped} 条")
    print("  保留城市分布:", kept["城市"].value_counts().to_dict())
    print("  保留方向分布:", kept["方向"].value_counts().to_dict())
    print("  保留匹配类型:", kept["匹配类型"].value_counts().to_dict())

    kept["招聘人数"] = pd.to_numeric(kept["招聘人数"], errors="coerce")
    kept["发布日期"] = kept["发布日期"].astype(str)

    cols = list(main_df.columns)

    exist = set(zip(main_df["notice_url"].astype(str),
                    main_df["岗位名称"].astype(str),
                    main_df["招聘单位"].astype(str)))
    fresh = kept[~kept.apply(
        lambda r: (str(r["notice_url"]), str(r["岗位名称"]),
                   str(r["招聘单位"])) in exist, axis=1)]
    print(f"\n新增去重：{len(kept)} 条中 {len(fresh)} 条是新的")

    merged = pd.concat([main_df[cols], fresh[cols]], ignore_index=True)
    print(f"合并后 {len(merged)} 条（原 {len(main_df)} + 新 {len(fresh)}）")

    if not BAK.exists():
        shutil.copy(MAIN, BAK)
        print(f"[备份] {BAK}")

    merged.to_csv(MAIN, index=False, encoding="utf-8-sig")
    print(f"[ok] 写入 {MAIN}")
    print(f"     城市数 {merged['城市'].nunique()}：{merged['城市'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
