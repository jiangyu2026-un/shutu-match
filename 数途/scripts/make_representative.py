# -*- coding: utf-8 -*-
"""把 741 个岗位名称归并成有代表性的岗位类型，并每类挑一条代表记录。"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / "data" / "jobs_tri_city.csv"
OUT = BASE / "data" / "jobs_representative.csv"

STAGES = ["高中", "初中", "小学", "中学", "中职", "职高", "中专", "完中"]


def stage_of(s: str) -> str:
    for st in STAGES:
        if st in s:
            return {"职高": "中职", "中专": "中职", "完中": "中学"}.get(st, st)
    return ""


def norm(name: str) -> str:
    s = str(name).strip().replace("　", " ")
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[（(][^）)]*[）)]", "", s)          # 去括号说明
    s = re.sub(r"(?<=[\u4e00-\u9fa5])[A-Za-z]?\d+$", "", s)  # 去尾部编号 1/2/C3
    s = re.sub(r"[一二三四五六七八九十]+$", "", s)
    st = stage_of(s)

# 教学类
    if "数学" in s and ("教师" in s or "老师" in s or "教学" in s or "班主任" in s
                        or "教练" in s):
        return f"{st}数学教师" if st else "数学教师"
    if "数学" in s and ("教研" in s or "课程" in s or "研发" in s):
        return "数学教研/课程研发"
    if "班主任" in s:
        return "班主任"
    # 医疗卫生
    if "医师" in s or ("医生" in s and any(k in s for k in ("公卫", "儿保", "妇保",
                                                          "健康", "疾病", "防保"))):
        return "公卫医师"
    # 基层服务
    if "支教" in s or "帮扶" in s or "乡村振兴" in s or "选调" in s:
        return "基层服务岗"
    # 科研
    if "科研" in s or "研究" in s:
        return "科研岗"
    # 行政/综合/财务/人事
    if any(k in s for k in ("管理", "科员", "行政", "财务", "人事", "综合",
                            "服务", "保障", "处置", "窗口", "文秘")):
        return "管理岗"
    # 专业技术
    if "专业技术" in s or "专技" in s:
        return "专业技术岗"
    if "工程师" in s or "技术" in s or "仪器" in s or "分析" in s:
        return "工程技术岗"
    if "教学岗位" in s or "教学岗" in s:
        return "教师（通用）"
    if "课程研发" in s or "课程开发" in s:
        return "数学教研/课程研发"
    if "辅导员" in s:
        return "辅导员"
    if "教师" in s or "讲师" in s:
        return f"{st}教师" if st else "教师（通用）"
    if any(k in s for k in ("数据", "算法", "人工智能")):
        return "数据/算法岗"
    return "其他"


def main() -> None:
    df = pd.read_csv(SRC, encoding="utf-8-sig")
    df["岗位类型"] = df["岗位名称"].map(norm)
    df["招聘人数"] = pd.to_numeric(df["招聘人数"], errors="coerce").fillna(0)

    vc = df["岗位类型"].value_counts()
    print(f"原始 {len(df)} 条 / {df['岗位名称'].nunique()} 个名称")
    print(f"归并后 {df['岗位类型'].nunique()} 个类型\n")
    print("前 20 类：")
    for t, n in vc.head(20).items():
        print(f"  {n:>5}  {t}")
    print(f"\n只出现 1–2 次的类型：{(vc <= 2).sum()} 个，合计 {vc[vc <= 2].sum()} 条")

    # 只保留 ≥5 条的类型，其余并入"其他"
    KEEP_MIN = 5
    keep = set(vc[vc >= KEEP_MIN].index)
    df["岗位类型"] = df["岗位类型"].where(df["岗位类型"].isin(keep), "其他（长尾）")
    print(f"\n保留 ≥{KEEP_MIN} 条的类型后：{df['岗位类型'].nunique()} 类")

    df["发布日期"] = pd.to_datetime(df["发布日期"], errors="coerce")
    order = df["岗位类型"].value_counts().index.tolist()
    chosen, used_types, city_count = [], set(), {}

    def pick(city: str, t: str) -> None:
        sub = df[(df["城市"] == city) & (df["岗位类型"] == t)].copy()
        if sub.empty:
            return
        sub["_has"] = (sub["招聘人数"] > 0).astype(int)
        r = sub.sort_values(["_has", "招聘人数", "发布日期"],
                            ascending=[False, False, False]).iloc[0]
        chosen.append(r)
        used_types.add(t)
        city_count[city] = city_count.get(city, 0) + 1

# 第一轮：每个城市保底一个
    for city in df["城市"].value_counts().index[::-1]:
        for t in df[df["城市"] == city]["岗位类型"].value_counts().index:
            if t not in used_types:
                pick(city, t)
                break

    # 第二轮：剩余岗位类型，按"当前选中最少的城市"分配
    for t in order:
        if t in used_types:
            continue
        sub = df[df["岗位类型"] == t].copy()
        sub["_c"] = sub["城市"].map(lambda c: city_count.get(c, 0))
        sub["_has"] = (sub["招聘人数"] > 0).astype(int)
        sub = sub.sort_values(["_c", "_has", "招聘人数", "发布日期"],
                              ascending=[True, False, False, False])
        r = sub.iloc[0]
        chosen.append(r)
        used_types.add(t)
        city_count[r["城市"]] = city_count.get(r["城市"], 0) + 1

    rep = pd.DataFrame(chosen)[[
        "岗位类型", "城市", "招聘单位", "学历要求", "招聘人数",
        "方向", "发布日期", "岗位名称", "notice_url",
    ]].rename(columns={"岗位名称": "原始岗位名称"})
    rep["该类型条数"] = rep["岗位类型"].map(
        df["岗位类型"].value_counts().to_dict())
    rep = rep.sort_values(["该类型条数"], ascending=False)
    rep.to_csv(OUT, index=False, encoding="utf-8-sig")

    print(f"\n[ok] {OUT}")
    print(f"     代表记录 {len(rep)} 条")
    print("     城市分布：", rep["城市"].value_counts().to_dict())
    print("\n代表样本：")
    print(rep[["岗位类型", "城市", "学历要求", "招聘人数", "该类型条数"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
