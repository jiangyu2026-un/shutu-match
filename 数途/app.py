import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(
    page_title="数途智能匹配系统",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA = Path(__file__).parent / "data"
courses = pd.read_csv(DATA / "courses.csv", encoding="utf-8-sig")
jobs = pd.read_csv(DATA / "jobs.csv", encoding="utf-8-sig")
TRI_PATH = DATA / "jobs_tri_city.csv"
tri = pd.read_csv(TRI_PATH, encoding="utf-8-sig") if TRI_PATH.exists() else pd.DataFrame()
DIMS = [c for c in courses.columns if c not in ["课程", "类别", "学分"]]
if "学分" not in courses.columns:
    courses["学分"] = 0
courses["学分"] = pd.to_numeric(courses["学分"], errors="coerce").fillna(0)

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

# =========================================================
# 样式
# =========================================================
st.markdown("""
<style>
:root {
    --primary: #2563eb;
    --primary-dark: #1d4ed8;
    --violet: #7c3aed;
    --ink: #0f172a;
    --muted: #64748b;
    --line: #e2e8f0;
    --card: rgba(255, 255, 255, 0.92);
}

html, body, [class*="css"] {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans SC", system-ui, sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 8% 0%, rgba(37, 99, 235, .10), transparent 26rem),
        radial-gradient(circle at 96% 14%, rgba(124, 58, 237, .09), transparent 24rem),
        linear-gradient(180deg, #f8fafc 0%, #eef4ff 100%);
}

.block-container {
    max-width: 1420px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #f7f9ff 100%);
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1rem;
}

[data-testid="stSidebar"] h2 {
    font-size: 1rem;
    color: var(--ink);
    margin-top: 0.5rem;
}

.hero {
    position: relative;
    overflow: hidden;
    padding: 2.1rem 2.3rem;
    border-radius: 24px;
    color: white;
    background: linear-gradient(120deg, #0f2a6b 0%, #1d4ed8 48%, #7c3aed 100%);
    box-shadow: 0 18px 50px rgba(29, 78, 216, .22);
    margin-bottom: 1.2rem;
}

.hero::after {
    content: "";
    position: absolute;
    right: -70px;
    top: -90px;
    width: 300px;
    height: 300px;
    border-radius: 50%;
    background: rgba(255, 255, 255, .12);
}

.hero-eyebrow {
    position: relative;
    z-index: 1;
    font-size: .78rem;
    letter-spacing: .18em;
    font-weight: 700;
    opacity: .78;
    margin-bottom: .65rem;
}

.hero h1 {
    position: relative;
    z-index: 1;
    margin: 0;
    font-size: 2.2rem;
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: -.02em;
    color: #ffffff !important;
}

.hero p {
    position: relative;
    z-index: 1;
    margin: .75rem 0 0;
    max-width: 760px;
    color: rgba(255, 255, 255, .86);
    font-size: .98rem;
    line-height: 1.7;
}

.hero-stats {
    position: relative;
    z-index: 1;
    display: flex;
    flex-wrap: wrap;
    gap: 2rem;
    margin-top: 1.4rem;
}

.hero-stats b {
    display: block;
    font-size: 1.45rem;
    line-height: 1.1;
}

.hero-stats span {
    display: block;
    margin-top: .25rem;
    font-size: .78rem;
    color: rgba(255, 255, 255, .68);
}

.side-brand {
    display: flex;
    align-items: center;
    gap: .7rem;
    padding: .4rem .2rem 1rem;
}

.side-logo {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    box-shadow: 0 8px 18px rgba(37, 99, 235, .25);
}

.side-brand-title {
    color: var(--ink);
    font-weight: 800;
    font-size: .98rem;
}

.side-brand-sub {
    color: var(--muted);
    font-size: .74rem;
    margin-top: .1rem;
}

.side-count {
    padding: .55rem .8rem;
    border-radius: 10px;
    background: #eff6ff;
    color: #1e40af;
    font-size: .82rem;
    margin-top: .35rem;
}

.section-head {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    margin: 1.1rem 0 .65rem;
}

.section-bar {
    width: 5px;
    height: 27px;
    border-radius: 99px;
    background: linear-gradient(180deg, #2563eb, #7c3aed);
    margin-top: 2px;
    flex: 0 0 auto;
}

.section-head h3 {
    margin: 0;
    font-size: 1.2rem;
    color: var(--ink);
    letter-spacing: -.01em;
}

.section-head p {
    margin: .2rem 0 0;
    color: var(--muted);
    font-size: .86rem;
}

.job-banner {
    background: rgba(255, 255, 255, .9);
    border: 1px solid var(--line);
    border-left: 5px solid var(--primary);
    border-radius: 14px;
    padding: .9rem 1.1rem;
    margin: .5rem 0 1rem;
    box-shadow: 0 8px 24px rgba(15, 23, 42, .04);
}

.job-title {
    font-weight: 800;
    color: var(--ink);
    font-size: 1.05rem;
}

.job-meta {
    color: var(--muted);
    font-size: .88rem;
    margin-top: .25rem;
}

[data-testid="stMetric"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 1rem 1.1rem;
    box-shadow: 0 8px 24px rgba(15, 23, 42, .05);
}

[data-testid="stMetricValue"] {
    color: var(--primary-dark);
    font-weight: 800;
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, .86);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: .35rem .55rem;
    box-shadow: 0 8px 24px rgba(15, 23, 42, .045);
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 12px;
    border: 1px solid #cbd5e1;
    font-weight: 600;
    transition: all .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: var(--primary);
    color: var(--primary-dark);
    transform: translateY(-1px);
}

div[data-baseweb="select"] > div {
    border-radius: 11px;
    border-color: var(--line);
}

div[data-testid="stAlert"] {
    border-radius: 14px;
}

.footer {
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-size: .8rem;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


def section_header(title, subtitle=None):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"""
        <div class="section-head">
            <div class="section-bar"></div>
            <div>
                <h3>{title}</h3>
                {sub}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(fig, height=420):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Microsoft YaHei, PingFang SC, Noto Sans SC, sans-serif",
            color="#334155",
            size=13,
        ),
        margin=dict(l=24, r=24, t=28, b=24),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.22,
            x=0.5,
            xanchor="center",
        ),
    )
    return fig


# =========================================================
# 数据逻辑
# =========================================================
PREREQ = {
    # 分析 / 代数
    "复变函数": ["数学分析"],
    "实变函数": ["数学分析"],
    "抽象代数": ["高等代数"],
    "最优化方法": ["数学分析", "高等代数"],
    # 概率统计
    "随机过程": ["概率论"],
    "数理统计": ["概率论"],
    "多元统计分析": ["数理统计"],
    "回归分析": ["数理统计"],
    "时间序列分析": ["数理统计"],
    "抽样调查": ["概率论"],
    "金融数学": ["概率论"],
    # 运算 / 建模
    "数值分析": ["数学分析", "高等代数"],
    "运筹学": ["高等代数"],
    "图论": ["离散数学"],
    "数学建模": ["数学分析", "高等代数", "概率论"],
    # 计算机
    "数据结构与算法": ["离散数学", "Python程序设计"],
    "数据库原理": ["数据结构与算法"],
    "机器学习": ["概率论", "数理统计", "Python程序设计"],
    "深度学习": ["机器学习"],
    "数据可视化": ["Python程序设计"],
}

SKILL_MAP = {
    "数学分析": ["数学分析", "实分析", "极限理论"],
    "高等代数": ["高等代数", "线性代数", "矩阵理论"],
    "解析几何": ["解析几何", "空间向量"],
    "常微分方程": ["微分方程", "动力系统"],
    "概率论": ["概率论", "随机过程基础"],
    "数理统计": ["数理统计", "统计推断", "假设检验"],
    "数值分析": ["数值计算", "数值方法", "科学计算"],
    "运筹学": ["运筹优化", "线性规划", "最优化方法"],
    "数学建模": ["数学建模", "模型构建", "MATLAB"],
    "数据结构与算法": ["数据结构", "算法设计", "复杂度分析"],
    "Python程序设计": ["Python", "编程能力", "数据处理"],
    "数据库原理": ["SQL", "数据库设计", "MySQL"],
    "机器学习": ["机器学习", "数据挖掘", "sklearn"],
    "深度学习": ["深度学习", "神经网络", "PyTorch/TensorFlow"],
    "时间序列分析": ["时间序列", "ARIMA", "预测建模"],
    "回归分析": ["回归分析", "多元统计", "SPSS/R"],
    "图论": ["图论", "网络分析"],
    "离散数学": ["离散数学", "组合数学"],
    "复变函数": ["复变函数", "复分析"],
    "实变函数": ["实变函数", "测度论"],
    "抽象代数": ["抽象代数", "群环域", "代数结构"],
    "随机过程": ["随机过程", "马尔可夫链", "布朗运动"],
    "多元统计分析": ["多元统计", "主成分分析", "聚类分析"],
    "抽样调查": ["抽样设计", "问卷设计", "调查分析"],
    "金融数学": ["金融数学", "期权定价", "风险度量"],
    "数据可视化": ["数据可视化", "Tableau", "ECharts"],
    "数学教学论": ["教学设计", "课程讲授", "教育测量"],
}

with st.sidebar:
    st.markdown(
        """
        <div class="side-brand">
            <div class="side-logo">数</div>
            <div>
                <div class="side-brand-title">数途智能匹配</div>
                <div class="side-brand-sub">课程 · 能力 · 岗位</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.header("我的课程")
    selected = st.multiselect("选择已修课程", courses["课程"].tolist())
    st.markdown(
        f'<div class="side-count">已选 <b>{len(selected)}</b> 门课程</div>',
        unsafe_allow_html=True,
    )

    st.divider()
    st.header("能力自评")
    st.caption("0 = 完全没学过，3 = 熟练掌握")
    self_rating = {d: st.slider(d, 0, 3, 1) for d in DIMS}

    st.divider()
    st.header("计分口径")
    score_mode = st.radio(
        "已修课程怎么折算成能力",
        ["最高水平", "学分加权"],
        help="最高水平：取该维度的最高编码；学分加权：按学分对这些课程的编码加权平均。",
    )

def course_ability(sel, mode):
    """把已修课程折算成 9 维能力（0—3）。"""
    base = courses[courses["课程"].isin(sel)]
    if base.empty:
        return np.zeros(len(DIMS))
    mat = base[DIMS].to_numpy(dtype=float)
    if mode == "最高水平":
        return mat.max(axis=0)
    w = base["学分"].to_numpy(dtype=float)
    out = np.zeros(len(DIMS))
    for j in range(len(DIMS)):
        mask = mat[:, j] > 0
        if mask.any() and w[mask].sum() > 0:
            out[j] = float(np.dot(w[mask], mat[mask, j]) / w[mask].sum())
    return out


self_arr = np.array([self_rating[d] for d in DIMS], dtype=float)
stu = np.clip(np.maximum(course_ability(selected, score_mode), self_arr), 0, 3)


def calc_score(need, ability):
    w = np.array(need, dtype=float)
    if np.sum(w) == 0:
        return 100.0
    return round(min(float(np.sum(w * ability) / np.sum(w * 3) * 100), 100), 1)


def calc_gap(need, ability):
    w = np.array(need, dtype=float)
    return int(np.sum(np.maximum(w - ability, 0) > 0))

TERM_ORDER = ["大三上", "大三下", "大四上", "大四下"]


@st.cache_data(show_spinner=False)
def plan_schedule(selected: tuple, self_rating_vals: tuple, job_name: str,
                  cap: int, start_term: str, mode: str = "最高水平") -> pd.DataFrame:
    """把补修课排进学期（一步前瞻 + 先修约束）。"""
    sel = list(selected)
    need = jobs.loc[jobs["岗位"] == job_name, DIMS].to_numpy(dtype=float)[0]
    total_w = float(np.sum(need) * 3)
    if total_w <= 0:
        return pd.DataFrame()

    cand = courses[(~courses["课程"].isin(sel)) & (courses["类别"] != "综合实践")]
    names = cand["课程"].tolist()
    vecs = cand[DIMS].to_numpy(dtype=float)
    pre = {n: list(PREREQ.get(n, [])) for n in names}

    ability = np.clip(
        np.maximum(course_ability(sel, mode), np.array(self_rating_vals, dtype=float)),
        0,
        3,
    )

    def step(i, ab):
        new = np.clip(np.maximum(ab, vecs[i]), 0, 3)
        return float(np.dot(need, new - ab) / total_w * 100.0), new

    def raw(ab):
        return float(np.dot(need, ab) / total_w * 100.0)

    def rollout(ab, taken, start_i, slots_left):
        """从当前状态出发，剩余学期按边际增益排完，返回最终（未封顶）匹配度。"""
        ab = ab.copy()
        base = set(taken)
        for t in range(start_i, len(TERM_ORDER)):
            budget = slots_left if t == start_i else cap
            picks = []
            while len(picks) < budget:
                best, best_g = None, 1e-9
                for i, n in enumerate(names):
                    if n in base or n in picks:
                        continue
                    if any(p not in base for p in pre[n]):
                        continue
                    g, _ = step(i, ab)
                    if g > best_g:
                        best, best_g = i, g
                if best is None:
                    break
                picks.append(names[best])
                ab = step(best, ab)[1]
            base.update(picks)
        return raw(ab)

    taken = set(sel)
    rows = []
    for t in range(TERM_ORDER.index(start_term), len(TERM_ORDER)):
        before = min(raw(ability), 100.0)
        term_base = set(taken)          # 同一年级内不能用本学期刚选的课当先修
        picked = []
        while len(picked) < cap:
            best, best_val = None, -1.0
            for i, n in enumerate(names):
                if n in term_base or n in picked:
                    continue
                if any(p not in term_base for p in pre[n]):
                    continue
                gain, ab2 = step(i, ability)
                if gain <= 1e-9:
                    continue
                value = rollout(ab2, term_base | {n}, t, cap - len(picked) - 1)
                if value > best_val:
                    best, best_val = i, value
            if best is None:
                break
            ability = step(best, ability)[1]
            picked.append(names[best])

        if picked:
            taken.update(picked)
            after = min(raw(ability), 100.0)
            rows.append({
                "学期": TERM_ORDER[t],
                "课程": "、".join(picked),
                "门数": len(picked),
                "本期提升": round(after - before, 1),
                "累计匹配度": round(after, 1),
            })
        else:
            selectable = [
                n for n in names
                if n not in term_base and all(p in term_base for p in pre[n])
            ]
            rows.append({
                "学期": TERM_ORDER[t],
                "课程": "（先修课未满足，跳过）" if not selectable else "（已无可再提升的补修课）",
                "门数": 0,
                "本期提升": 0.0,
                "累计匹配度": round(before, 1),
            })
    return pd.DataFrame(rows)


# =========================================================
# 顶部主视觉
# =========================================================
st.markdown(
    f"""
    <div class="hero">
        <div class="hero-eyebrow">CAREER INTELLIGENCE · LEARNING PATH</div>
        <h1>数途智能匹配系统</h1>
        <p>
            选择你学过的课程，系统基于岗位能力模型给出匹配度、能力缺口与学习路径建议。
            从课程到能力，从能力到岗位，让每一步学习都有方向。
        </p>
        <div class="hero-stats">
            <div><b>{len(jobs)}</b><span>目标岗位</span></div>
            <div><b>{len(DIMS)}</b><span>能力维度</span></div>
            <div><b>{len(selected)}</b><span>已选课程</span></div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 需求侧：各城市数学类岗位结构
# =========================================================
tri_stats = None

if len(tri) > 0:
    n_city = tri["城市"].nunique()
    section_header(
        f"需求侧：{n_city} 城数学类岗位结构",
        f"{n_city} 地人社局公开招聘公告中的数学类专业岗位，用于观察真实需求结构。",
    )

    dedup = st.checkbox("剔除完全重复的记录", value=True, key="tri_dedup")
    tdf = (tri.drop_duplicates() if dedup else tri).copy()
    tdf["招聘人数"] = pd.to_numeric(tdf["招聘人数"], errors="coerce").fillna(0)

    teach_share = float((tdf["方向"] == "教学/教师").mean() * 100)
    algo_share = float((tdf["方向"] == "数据/算法/AI").mean() * 100)
    bj_share = float((tdf["城市"] == "北京").mean() * 100)
    dates = f"{tdf['发布日期'].min()} 至 {tdf['发布日期'].max()}"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("岗位条数", f"{len(tdf):,}")
    m2.metric("招聘人数", f"{int(tdf['招聘人数'].sum()):,}")
    m3.metric("教学/教师占比", f"{teach_share:.1f}%")
    m4.metric("数据/算法/AI 占比", f"{algo_share:.1f}%")

    tri_stats = {
        "n_raw": len(tri),
        "n": len(tdf),
        "hire": int(tdf["招聘人数"].sum()),
        "teach": teach_share,
        "algo": algo_share,
        "bj": bj_share,
        "dates": dates,
    }

    if HAS_PLOTLY:
        DIR_COLORS = {
            "教学/教师": "#2563eb",
            "统计/审计": "#7c3aed",
            "管理/行政": "#0ea5e9",
            "数据/算法/AI": "#f59e0b",
            "科研": "#10b981",
            "其他": "#94a3b8",
        }
        left, right = st.columns([1.1, 0.9], gap="large")

        with left:
            with st.container(border=True):
                st.markdown("#### 城市 × 岗位方向")
                mode = st.radio(
                    "数值口径",
                    ["占比（%）", "绝对数量"],
                    horizontal=True,
                    label_visibility="collapsed",
                )
                ct = tdf.groupby(["城市", "方向"]).size().unstack(fill_value=0)
                if mode == "占比（%）":
                    data = (ct.div(ct.sum(axis=1), axis=0) * 100).round(1)
                    y_title = "占比（%）"
                else:
                    data = ct
                    y_title = "岗位条数"
                fig = go.Figure()
                for d in data.columns:
                    fig.add_bar(
                        x=[str(c) for c in data.index],
                        y=data[d].tolist(),
                        name=d,
                        marker_color=DIR_COLORS.get(d, "#94a3b8"),
                    )
                fig.update_layout(barmode="stack", yaxis_title=y_title, xaxis_title="")
                if mode == "占比（%）":
                    fig.update_layout(yaxis=dict(range=[0, 100]))
                style_figure(fig, height=380)
                fig.update_layout(
                    legend=dict(orientation="h", yanchor="top", y=-0.14, x=0,
                                font=dict(size=11)),
                    margin=dict(l=24, r=24, t=28, b=80),
                )
                st.plotly_chart(
                    fig, use_container_width=True, config={"displayModeBar": False}
                )

        with right:
            with st.container(border=True):
                st.markdown("#### 各城市学历结构")
                edu_src = tdf["学历要求"].replace({"研究生（硕士及以上）": "硕士"})
                edu = (
                    tdf.assign(学历=edu_src)
                    .groupby(["城市", "学历"])
                    .size()
                    .unstack(fill_value=0)
                )
                pct = (edu.div(edu.sum(axis=1), axis=0) * 100).round(1)
                order = [c for c in ["大专", "本科", "硕士", "博士", "未注明"] if c in pct.columns]
                order += [c for c in pct.columns if c not in order]
                pct = pct[order]
                EDU_COLORS = {
                    "大专": "#94a3b8", "本科": "#38bdf8", "硕士": "#2563eb",
                    "博士": "#7c3aed", "未注明": "#cbd5e1",
                }
                fig2 = go.Figure()
                for e in pct.columns:
                    fig2.add_bar(
                        x=[str(c) for c in pct.index],
                        y=pct[e].tolist(),
                        name=e,
                        marker_color=EDU_COLORS.get(e, "#94a3b8"),
                    )
                fig2.update_layout(
                    barmode="stack",
                    yaxis_title="占比（%）",
                    yaxis=dict(range=[0, 100]),
                    xaxis_title="",
                )
                style_figure(fig2, height=380)
                fig2.update_layout(
                    legend=dict(orientation="h", yanchor="top", y=-0.14, x=0,
                                font=dict(size=11)),
                    margin=dict(l=24, r=24, t=28, b=80),
                )
                st.plotly_chart(
                    fig2, use_container_width=True, config={"displayModeBar": False}
                )

        with st.container(border=True):
            st.markdown("#### 各方向岗位占比")
            cnt = tdf["方向"].value_counts()
            fig3 = go.Figure(
                go.Bar(
                    x=cnt.values.tolist()[::-1],
                    y=cnt.index.tolist()[::-1],
                    orientation="h",
                    marker_color=[DIR_COLORS.get(d, "#94a3b8") for d in cnt.index[::-1]],
                    text=[f"{v}（{v / len(tdf) * 100:.1f}%）" for v in cnt.values.tolist()[::-1]],
                    textposition="outside",
                    cliponaxis=False,
                )
            )
            fig3.update_layout(xaxis_title="岗位条数", showlegend=False)
            style_figure(fig3, height=300)
            fig3.update_layout(xaxis=dict(range=[0, max(cnt.values) * 1.30]))
            st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

        with st.container(border=True):
            st.markdown("#### 城市对比（北京单列）")
            n_map = tdf["城市"].value_counts().to_dict()
            cities = [c for c in n_map if c != "北京"]
            has_bj = "北京" in n_map

            ct2 = (tdf.groupby(["城市", "方向"]).size()
                   .unstack(fill_value=0))
            pct2 = (ct2.div(ct2.sum(axis=1), axis=0) * 100)

            xs = [f"{c}（n={n_map[c]}）" for c in cities]
            seq = list(cities)
            if has_bj:
                xs += ["", f"北京（n={n_map['北京']}）"]
                seq += [None, "北京"]

            fig4 = go.Figure()
            for d in pct2.columns:
                ys = [0 if c is None else float(pct2.loc[c, d]) for c in seq]
                fig4.add_bar(x=xs, y=ys, name=d,
                             marker_color=DIR_COLORS.get(d, "#94a3b8"))
            fig4.update_layout(
                barmode="stack",
                yaxis_title="占比（%）",
                yaxis=dict(range=[0, 100]),
                xaxis_title="",
            )
            if has_bj:
                fig4.add_shape(
                    type="line", xref="x", yref="paper",
                    x0=len(cities) - 0.5, x1=len(cities) - 0.5,
                    y0=0, y1=1,
                    line=dict(color="#dc2626", width=1.2, dash="dot"),
                )
                fig4.add_annotation(
                    x=f"北京（n={n_map['北京']}）", y=1.06, yref="paper",
                    text="北京单列（不参与城市间比较）", showarrow=False,
                    font=dict(size=12, color="#dc2626"),
                )
            style_figure(fig4, height=360)
            fig4.update_layout(
                legend=dict(orientation="h", yanchor="top", y=-0.18, x=0,
                            font=dict(size=11)),
                margin=dict(l=24, r=24, t=52, b=92),
            )
            st.plotly_chart(fig4, use_container_width=True,
                            config={"displayModeBar": False})
            st.caption(
                "北京样本量远大于其他城市（占 "
                f"{tdf['城市'].value_counts(normalize=True).get('北京', 0)*100:.1f}%），"
                "柱形看起来会和别的一样高，但**绝对条数差了几十倍**——"
                "所以把它隔开单画，只用于看结构，不参与城市间数量比较。"
                "括号内为该城市样本量，样本越小占比越不稳定。"
            )

    st.markdown(
        f'''
        <div class="job-banner">
            <div class="job-title">这一组数据说明了两件事</div>
            <div class="job-meta">
                ① 岗位高度集中在教育赛道：教学/教师占 {teach_share:.1f}%，
                数据/算法/AI 仅 {algo_share:.1f}%，与“数学=算法岗”的公众印象存在明显偏差。<br>
                ② 样本城市分布不均：北京占 {bj_share:.1f}%，
                比较城市差异时需要说明抽样代表性，或按城市加权后再下结论。
            </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )


    st.caption(f"数据来源：{n_city} 地人社局公开招聘公告（notice_url 可回溯），发布日期 {dates}。")

# =========================================================
# 代表性岗位样本（每个岗位类型留一条，城市尽量分散）
# =========================================================
REP_PATH = DATA / "jobs_representative.csv"
if REP_PATH.exists():
    rep = pd.read_csv(REP_PATH, encoding="utf-8-sig")
    section_header(
        "代表性岗位样本",
        f"原始 741 个岗位名称归并为 {rep['岗位类型'].nunique()} 类，"
        "每类只保留一条代表记录，并保证每个城市至少有一条。",
    )

    c1, c2 = st.columns([1, 2])
    with c1:
        city_pick = st.multiselect(
            "城市",
            rep["城市"].unique().tolist(),
            default=rep["城市"].unique().tolist(),
            key="rep_city",
        )
    with c2:
        dir_pick = st.multiselect(
            "岗位方向",
            rep["方向"].unique().tolist(),
            default=rep["方向"].unique().tolist(),
            key="rep_dir",
        )

    view = rep[rep["城市"].isin(city_pick) & rep["方向"].isin(dir_pick)]

    st.dataframe(
        view[["岗位类型", "城市", "招聘单位", "学历要求", "招聘人数", "该类型条数"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "招聘人数": st.column_config.NumberColumn(format="%d 人"),
            "该类型条数": st.column_config.NumberColumn("同类岗位条数", format="%d 条"),
        },
    )

    st.caption(
        "这张表回答的是「有哪些类型的岗位」，所以每类只留一条；"
        "上面的结构分析（方向占比、学历分布）必须用全量记录，"
        "两者口径不同，不能混用。"
    )

# =========================================================
# 岗位匹配
# =========================================================
section_header("岗位匹配度对比", "选择目标岗位，查看能力匹配、岗位薪资与能力缺口。")

compare = st.checkbox("开启多岗位对比模式")

if compare:
    picked = st.multiselect(
        "选择要对比的岗位（可多选）",
        jobs["岗位"].tolist(),
        default=jobs["岗位"].tolist()[:3],
    )

    if not picked:
        st.warning("请至少选择一个岗位")
        st.stop()

    rows = []
    for jn in picked:
        r = jobs[jobs["岗位"] == jn].iloc[0]
        need = r[DIMS].to_numpy(dtype=float)
        rows.append(
            {
                "岗位": jn,
                "城市": r["城市"],
                "月薪下限": int(r["薪资下限"]),
                "月薪上限": int(r["薪资上限"]),
                "匹配度": calc_score(need, stu),
                "缺口数": calc_gap(need, stu),
            }
        )

    cmp_df = pd.DataFrame(rows).sort_values("匹配度", ascending=False)

    with st.container(border=True):
        st.dataframe(
            cmp_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "匹配度": st.column_config.ProgressColumn(
                    "匹配度", min_value=0, max_value=100, format="%.1f 分"
                ),
                "月薪下限": st.column_config.NumberColumn(
                    "月薪下限", format="%d 元"
                ),
                "月薪上限": st.column_config.NumberColumn(
                    "月薪上限", format="%d 元"
                ),
            },
        )

    best = cmp_df.iloc[0]
    st.success(
        "最适合你的岗位：%s（匹配度 %.1f 分，%s，月薪 %d ~ %d 元）"
        % (
            best["岗位"],
            best["匹配度"],
            best["城市"],
            best["月薪下限"],
            best["月薪上限"],
        )
    )

    if HAS_PLOTLY:
        with st.container(border=True):
            fig = go.Figure()
            fig.add_bar(
                x=cmp_df["岗位"],
                y=cmp_df["匹配度"],
                name="匹配度",
                marker_color="#4F8EF7",
                text=[f"{v:.1f}" for v in cmp_df["匹配度"]],
                textposition="outside",
                cliponaxis=False,
            )
            fig.update_layout(
                yaxis=dict(range=[0, 105], title="匹配度得分", gridcolor="#eef2f7"),
                xaxis=dict(showgrid=False),
                showlegend=False,
            )
            style_figure(fig, height=360)
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

    section_header(
        "多岗位能力需求叠加对比",
        "同一张图上对比各岗位的能力需求轮廓，蓝色实线为你当前的能力水平。",
    )

    show_stu = st.checkbox("叠加显示我的能力", value=True)

    if HAS_PLOTLY:
        with st.container(border=True):
            colors = ["#FF6B6B", "#4F8EF7", "#51CF66", "#FFC078", "#CC5DE8"]
            fig = go.Figure()

            for i, jn in enumerate(cmp_df["岗位"].tolist()):
                r = jobs[jobs["岗位"] == jn].iloc[0]
                need_arr = r[DIMS].to_numpy(dtype=float)
                c = colors[i % len(colors)]
                fig.add_trace(
                    go.Scatterpolar(
                        r=list(need_arr) + [need_arr[0]],
                        theta=list(DIMS) + [DIMS[0]],
                        name=jn,
                        mode="lines",
                        line=dict(color=c, width=2),
                        fill="toself",
                        fillcolor="rgba(128,128,128,0.05)",
                    )
                )

            if show_stu:
                fig.add_trace(
                    go.Scatterpolar(
                        r=list(stu) + [stu[0]],
                        theta=list(DIMS) + [DIMS[0]],
                        name="我的能力",
                        mode="lines+markers",
                        line=dict(color="#1E88E5", width=3),
                        marker=dict(size=6),
                    )
                )

            fig.update_layout(
                polar=dict(
                    bgcolor="rgba(255,255,255,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[0, 3],
                        gridcolor="#e2e8f0",
                        linecolor="#e2e8f0",
                    ),
                    angularaxis=dict(gridcolor="#e2e8f0", linecolor="#e2e8f0"),
                ),
            )
            style_figure(fig, height=520)
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )
    else:
        st.info("雷达图需要安装 plotly，在黑窗口运行：pip install plotly")

    section_header("岗位详情", "选择要查看详情的岗位。")
    job_name = st.selectbox("选择岗位", cmp_df["岗位"].tolist())

else:
    section_header("选择目标岗位", "先确定目标岗位，系统会为你生成能力诊断与学习路径。")
    job_name = st.selectbox("岗位", jobs["岗位"].tolist())

row = jobs[jobs["岗位"] == job_name].iloc[0]
need = row[DIMS].to_numpy(dtype=float)

st.markdown(
    f"""
    <div class="job-banner">
        <div class="job-title">{job_name}</div>
        <div class="job-meta">{row["城市"]} ｜ 月薪 {int(row["薪资下限"])} ~ {int(row["薪资上限"])} 元</div>
    </div>
    """,
    unsafe_allow_html=True,
)

score = calc_score(need, stu)
gap_df = pd.DataFrame(
    {"能力维度": DIMS, "岗位需求": need, "你的能力": stu}
)
gap_df["缺口"] = np.maximum(need - stu, 0)
gap_df = gap_df[gap_df["缺口"] > 0].sort_values("缺口", ascending=False)

c1, c2, c3 = st.columns(3)
c1.metric("匹配度得分", f"{score:.1f} 分")
c2.metric("能力缺口数", f"{len(gap_df)} 个")
c3.metric("目标岗位", job_name)

st.progress(
    min(max(score / 100, 0.0), 1.0),
    text=f"综合匹配度 {score:.1f}%",
)

_alt_mode = "学分加权" if score_mode == "最高水平" else "最高水平"
_alt_score = calc_score(
    need, np.clip(np.maximum(course_ability(selected, _alt_mode), self_arr), 0, 3)
)
st.caption(
    f"口径敏感性：当前按「{score_mode}」折算（{score:.1f} 分）；"
    f"同一份选课若改用「{_alt_mode}」，匹配度为 {_alt_score:.1f} 分"
    f"（相差 {_alt_score - score:+.1f} 分）。"
)

# =========================================================
# 能力诊断
# =========================================================
section_header("能力诊断", "查看岗位能力需求、你的能力水平与优先补修方向。")

col1, col2 = st.columns([1.05, 0.95], gap="large")

with col1:
    with st.container(border=True):
        st.markdown("#### 能力雷达图")
        st.caption("紫色为岗位需求，蓝色为你的当前能力。")

        if HAS_PLOTLY:
            fig = go.Figure()
            fig.add_trace(
                go.Scatterpolar(
                    r=list(need) + [need[0]],
                    theta=list(DIMS) + [DIMS[0]],
                    name="岗位需求",
                    fill="toself",
                    line=dict(color="#7C5CFF"),
                    fillcolor="rgba(124,92,255,0.2)",
                )
            )
            fig.add_trace(
                go.Scatterpolar(
                    r=list(stu) + [stu[0]],
                    theta=list(DIMS) + [DIMS[0]],
                    name="你的能力",
                    fill="toself",
                    line=dict(color="#4F8EF7"),
                    fillcolor="rgba(79,142,247,0.3)",
                )
            )
            fig.update_layout(
                polar=dict(
                    bgcolor="rgba(255,255,255,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[0, 3],
                        gridcolor="#e2e8f0",
                        linecolor="#e2e8f0",
                    ),
                    angularaxis=dict(gridcolor="#e2e8f0", linecolor="#e2e8f0"),
                ),
            )
            style_figure(fig, height=430)
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )
        else:
            st.info("雷达图需要安装 plotly，在黑窗口运行：pip install plotly")

with col2:
    with st.container(border=True):
        st.markdown("#### 能力缺口与补修建议")

        if len(gap_df) > 0:
            st.dataframe(
                gap_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "岗位需求": st.column_config.NumberColumn(format="%.1f"),
                    "你的能力": st.column_config.NumberColumn(format="%.1f"),
                    "缺口": st.column_config.ProgressColumn(
                        "缺口", min_value=0, max_value=3, format="%.1f"
                    ),
                },
            )

            st.markdown("**推荐补修课程**")
            for dim in gap_df["能力维度"].tolist():
                sug = courses[
                    (courses[dim] > 0) & (~courses["课程"].isin(selected))
                ].sort_values(dim, ascending=False)["课程"].tolist()[:3]
                if sug:
                    st.markdown(
                        f"**{dim}**  \n" + " ".join(f"`{s}`" for s in sug)
                    )
        else:
            st.balloons()
            st.success("当前课程已完全覆盖该岗位能力需求！")

# =========================================================
# 学习路径
# =========================================================
section_header(
    "学习路径推荐",
    "按能补多少缺口自动排序，越靠前越优先修；已修课程不会重复推荐。",
)

if len(gap_df) == 0:
    st.success("无需补修，当前能力已满足岗位要求！")
else:
    w = need
    total_w = np.sum(w * 3)
    candidates = courses[
        (~courses["课程"].isin(selected)) & (courses["类别"] != "综合实践")
    ].copy()

    path_rows = []
    sim_ability = stu.copy()

    for _, c in candidates.iterrows():
        cvec = c[DIMS].to_numpy(dtype=float)
        new_ability = np.clip(np.maximum(sim_ability, cvec), 0, 3)
        gain = np.sum(w * (new_ability - sim_ability)) / total_w * 100
        covered = [
            d
            for d in DIMS
            if c[d] > sim_ability[DIMS.index(d)]
            and sim_ability[DIMS.index(d)] < need[DIMS.index(d)]
        ]
        path_rows.append(
            {
                "课程": c["课程"],
                "类别": c["类别"],
                "匹配度提升": round(gain, 1),
                "补齐维度": "、".join(covered) if covered else "—",
            }
        )

    path_df = pd.DataFrame(path_rows).sort_values(
        "匹配度提升", ascending=False
    )
    path_df.insert(0, "顺序", range(1, len(path_df) + 1))

    with st.container(border=True):
        st.dataframe(
            path_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "匹配度提升": st.column_config.NumberColumn(
                    "单修提升（分）", format="+%.1f 分"
                )
            },
        )
        st.caption(
            "「单修提升」按只修这一门课计算；同时修多门时重叠的能力不会重复计分，"
            "所以几门课的提升不能直接相加。"
        )

    top3 = path_df.head(3)["课程"].tolist()
    st.info("建议优先修这 3 门：%s" % "、".join(top3))

    sim = stu.copy()
    for cname in top3:
        cvec = courses[courses["课程"] == cname][DIMS].to_numpy(dtype=float)[0]
        sim = np.clip(np.maximum(sim, cvec), 0, 3)

    new_score = calc_score(need, sim)
    st.success(
        "修完这 3 门后，匹配度预计从 %.1f 分 提升到 %.1f 分（+%.1f 分）"
        % (score, new_score, round(new_score - score, 1))
    )

# =========================================================
# 简历关键词
# =========================================================
section_header(
    "简历关键词生成",
    "根据你选择的课程，自动提取简历上可以写的技能关键词，并生成一段自我评价。",
)

if not selected:
    st.warning("请先在左侧选择已修课程")
else:
    all_skills = []
    for c in selected:
        if c in SKILL_MAP:
            all_skills.extend(SKILL_MAP[c])

    seen = set()
    skills = []
    for s in all_skills:
        if s not in seen:
            seen.add(s)
            skills.append(s)

    job_keywords = []
    for dim in DIMS:
        if need[DIMS.index(dim)] > 0:
            for c in selected:
                if (
                    courses[courses["课程"] == c][dim].values[0] > 0
                    and c in SKILL_MAP
                ):
                    job_keywords.extend(SKILL_MAP[c])

    job_keywords = list(dict.fromkeys(job_keywords))

    with st.container(border=True):
        st.write("**你具备的技能关键词（%d 个）：**" % len(skills))
        st.markdown(" ".join(["`%s`" % s for s in skills]))

        if job_keywords:
            st.write("**与「%s」高度相关的关键词：**" % job_name)
            st.markdown(
                " ".join(["`%s`" % s for s in job_keywords[:10]])
            )

        st.write("**简历自我评价（可直接复制）：**")
        n = len(selected)
        top_skills = skills[:6] if len(skills) >= 6 else skills
        intro = (
            "数学专业背景，已完成 %d 门核心课程学习，具备扎实的数理基础。"
            "熟练掌握 %s 等技能，"
            "能够运用数学建模与数据分析方法解决实际问题。"
            "具备良好的逻辑思维能力与自主学习能力，"
            "希望在%s方向深入发展。"
            % (n, "、".join(top_skills), job_name)
        )
        st.code(intro, language="text")
        st.caption("提示：点击代码框右上角的复制按钮即可一键复制")

# =========================================================
# 学期选课规划
# =========================================================
section_header(
    "学期选课规划",
    "根据目标岗位的能力缺口，自动把推荐课程排进未来学期，考虑先修关系和每学期选课上限。",
)

sched_df = pd.DataFrame()
final_score = score

if len(gap_df) == 0:
    st.success("当前能力已满足岗位要求，无需额外排课！")
else:
    max_per_term = st.slider("每学期最多选几门补修课", 1, 5, 3)
    start_term = st.selectbox(
        "从哪个学期开始排",
        ["大三上", "大三下", "大四上", "大四下"],
        index=0,
    )

    sched_df = plan_schedule(
        tuple(selected),
        tuple(self_rating[d] for d in DIMS),
        job_name,
        max_per_term,
        start_term,
        score_mode,
    )

    if sched_df.empty:
        st.warning("没有可安排的补修课，可能已没有提升空间")
    else:
        with st.container(border=True):
            st.dataframe(
                sched_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "本期提升": st.column_config.NumberColumn(
                        "本期提升（分）", format="+%.1f"
                    ),
                    "累计匹配度": st.column_config.NumberColumn(
                        "累计匹配度（分）", format="%.1f"
                    ),
                },
            )
        st.caption(
            "排课使用一步前瞻：每门课不只看本学期能提多少分，"
            "还会评估它能否解锁后续更高价值的课程。"
        )

        final_score = float(sched_df["累计匹配度"].iloc[-1])
        st.success(
            "按此规划修完 %d 门课后，匹配度预计从 %.1f 分 提升到 %.1f 分（+%.1f 分）"
            % (
                int(sched_df["门数"].sum()),
                score,
                final_score,
                round(final_score - score, 1),
            )
        )

        csv_data = sched_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="下载选课规划（CSV）",
            data=csv_data,
            file_name="选课规划_%s.csv" % job_name,
            mime="text/csv",
            use_container_width=True,
        )

# =========================================================
# 诊断报告
# =========================================================
def _bar(value, total, color="#2563eb"):
    """报告里的迷你条形：value/total 的百分比。"""
    pct = 0.0 if total <= 0 else max(0.0, min(100.0, float(value) / float(total) * 100))
    return (
        f'<div class="mbar"><span style="width:{pct:.0f}%;background:{color}"></span></div>'
    )


def build_report(sel, job_name, need, stu, gaps, sched, score, final, tri_stats, mode):
    """生成可打印的单页 HTML 报告（浏览器直接打印即可转 PDF）。"""
    today = pd.Timestamp.now().strftime("%Y-%m-%d")

    course_rows = ""
    for n in sel:
        row = courses[courses["课程"] == n].iloc[0]
        covered = [
            d for d in DIMS if row[d] > 0 and need[DIMS.index(d)] > 0
        ]
        course_rows += (
            f"<tr><td>{n}</td><td class='c'>{row['类别']}</td>"
            f"<td>{'、'.join(covered) if covered else '—'}</td></tr>"
        )

    gap_rows = ""
    for _, r in gaps.iterrows():
        dim = r["能力维度"]
        i = DIMS.index(dim)
        sug = courses[(courses[dim] > 0) & (~courses["课程"].isin(sel))].sort_values(
            dim, ascending=False
        )["课程"].tolist()[:2]
        gap_rows += (
            f"<tr><td>{dim}</td>"
            f"<td class='c'>{need[i]:.0f}</td>"
            f"<td class='c'>{stu[i]:.0f}</td>"
            f"<td class='c'>{r['缺口']:.1f}</td>"
            f"<td class='c'>{'、'.join(sug) if sug else '—'}</td></tr>"
        )
    if not gap_rows:
        gap_rows = "<tr><td colspan='5' class='c'>当前没有任何能力缺口</td></tr>"

    path_block = ""
    if sched is not None and len(sched) > 0:
        rows = "".join(
            f"<tr><td class='c'>{r['学期']}</td><td>{r['课程']}</td>"
            f"<td class='c'>{int(r['门数'])}</td>"
            f"<td class='c'>+{r['本期提升']:.1f}</td>"
            f"<td class='c'>{r['累计匹配度']:.1f}</td></tr>"
            for _, r in sched.iterrows()
        )
        path_block = f"""
        <h2>三、补修路径</h2>
        <table><tr><th class="c">学期</th><th>课程</th><th class="c">门数</th>
        <th class="c">本期提升</th><th class="c">累计匹配度</th></tr>{rows}</table>
        <p class="note">排课考虑先修关系与每学期选课上限，并使用一步前瞻，避免把同一份能力重复计分。</p>
        """
    else:
        path_block = (
            "<h2>三、补修路径</h2>"
            "<p class='note'>当前能力已满足该岗位要求，无需安排补修课程。</p>"
        )

    demand_block = ""
    if tri_stats:
        demand_block = f"""
        <h2>四、需求侧背景</h2>
        <div class="box">
            <div class="b"><b>{tri_stats["n"]:,}</b><span>有效岗位条数</span></div>
            <div class="b"><b>{tri_stats["teach"]:.1f}%</b><span>教学/教师岗位占比</span></div>
            <div class="b"><b>{tri_stats["algo"]:.1f}%</b><span>数据/算法/AI 占比</span></div>
            <div class="b"><b>{tri_stats["bj"]:.1f}%</b><span>北京样本占比</span></div>
        </div>
        <p class="note">数据来源：三地人社局公开招聘公告（公告链接可回溯），发布日期
        {tri_stats["dates"]}。原始记录 {tri_stats["n_raw"]:,} 条，剔除完全重复后
        {tri_stats["n"]:,} 条。样本城市分布不均，跨城市比较需谨慎。</p>
        """

    css = """
    <style>
     body{font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif;
       color:#142B48;max-width:900px;margin:36px auto;padding:0 22px;line-height:1.75}
     h2{font-size:15px;margin:26px 0 10px;border-left:4px solid #2563eb;padding-left:9px}
     table{width:100%;border-collapse:collapse;font-size:12px;margin:8px 0}
     th{background:#142B48;color:#fff;font-weight:600;padding:7px 9px;text-align:left}
     td{border-bottom:1px solid #E6EAF2;padding:6px 9px;vertical-align:middle}
     td.c,th.c{text-align:center}
     .hd{background:linear-gradient(120deg,#0f2a6b,#1d4ed8 55%,#7c3aed);color:#fff;
       border-radius:12px;padding:22px 26px}
     .hd h1{margin:0 0 6px;font-size:22px}
     .hd div{font-size:12px;opacity:.85;line-height:1.9}
     .box{display:flex;gap:10px;margin:14px 0}
     .b{flex:1;border:1px solid #E6EAF2;border-radius:8px;padding:11px 13px}
     .b b{display:block;font-size:21px;color:#2563eb}
     .b span{font-size:11px;color:#64748B}
     .note{background:#F5F7FA;border:1px solid #E6EAF2;border-radius:8px;
       padding:12px 16px;font-size:11.5px;color:#475569;line-height:1.8}
     .mbar{background:#EEF3FB;border-radius:99px;height:7px;width:100%;overflow:hidden}
     .mbar span{display:block;height:7px;border-radius:99px}
     @media print{ body{margin:0} .hd{-webkit-print-color-adjust:exact;print-color-adjust:exact} }
    </style>
    """

    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>数途诊断报告 · {job_name}</title>{css}</head><body>
<div class="hd">
  <h1>数途 · 数学类专业能力—岗位匹配诊断报告</h1>
  <div>目标岗位：{job_name}　｜　生成日期：{today}　｜　已修课程：{len(sel)} 门<br>
  能力模型：{len(DIMS)} 个维度 × 0—3 级编码　｜　计分口径：{mode}　｜
  匹配度 = Σ(需求权重 × 能力) ÷ Σ(需求权重 × 3)</div>
</div>
<div class="box">
  <div class="b"><b>{score:.1f}%</b><span>当前匹配度</span></div>
  <div class="b"><b>{len(gaps)} 项</b><span>能力缺口</span></div>
  <div class="b"><b>{len(sel)} 门</b><span>已修课程</span></div>
  <div class="b"><b>{final:.1f}%</b><span>按规划补修后</span></div>
</div>
<h2>一、已修课程</h2>
<table><tr><th>课程</th><th class="c">类别</th><th>与目标岗位相关的覆盖维度</th></tr>
{course_rows or "<tr><td colspan='3' class='c'>尚未选择课程</td></tr>"}</table>
<h2>二、能力覆盖与缺口</h2>
<table><tr><th>能力维度</th><th class="c">岗位需求</th><th class="c">你的能力</th>
<th class="c">缺口</th><th class="c">建议补修课程</th></tr>{gap_rows}</table>
{path_block}
{demand_block}
<h2>五、方法与局限</h2>
<div class="note">
能力编码 0—3：0 未发现覆盖 / 1 间接涉及 / 2 有明确教学内容 / 3 明确教学且含实践训练。<br>
已修课程按「{mode}」折算为能力：最高水平取该维度的最高编码，学分加权则按学分加权平均。<br>
个人能力取「课程折算能力」与「自评能力」的较大值，反映课程供给与自我评估的综合水平。<br>
本报告衡量的是<b>课程体系与岗位需求的匹配程度</b>，不是就业率预测，也不代表学生个人能力评价；
不应以单一分数作为课程增删或个人选择的唯一依据。
</div>
</body></html>"""


section_header("生成诊断报告", "生成可打印的单页 HTML 报告，浏览器里按 Ctrl+P 即可另存为 PDF。")

r1, r2 = st.columns([1, 1], gap="small")
with r1:
    st.download_button(
        "⬇ 下载诊断报告（HTML）",
        build_report(
            selected, job_name, need, stu, gap_df, sched_df, score, final_score,
            tri_stats, score_mode,
        ).encode("utf-8"),
        file_name="数途诊断报告_%s.html" % job_name,
        mime="text/html",
        use_container_width=True,
    )
with r2:
    if len(gap_df) > 0:
        report_df = gap_df.copy()
        report_df.insert(0, "目标岗位", job_name)
        st.download_button(
            "⬇ 下载缺口明细（CSV）",
            report_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="岗位匹配诊断_%s.csv" % job_name,
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.caption("当前没有能力缺口，无需导出明细")

st.caption(
    "报告包含：已修课程、能力缺口表、补修路径、需求侧背景数据、方法与局限说明。"
)

# =========================================================
# 数据来源与管理
# =========================================================
section_header("数据来源与管理", "数据可追溯是这套系统的底线。")

d1, d2, d3 = st.columns(3, gap="small")
with d1:
    st.metric("课程库", f"{len(courses)} 门", f"{courses['类别'].nunique()} 个类别")
with d2:
    st.metric("目标岗位库", f"{len(jobs)} 个", f"{jobs['城市'].nunique()} 个城市")
with d3:
    st.metric("三城岗位公告", f"{len(tri):,} 条" if len(tri) else "—",
              f"去重后 {tri_stats['n']:,} 条" if tri_stats else "未接入")

left, right = st.columns([1.2, 1], gap="large")

with left:
    with st.container(border=True):
        st.markdown("#### 版本与更新记录")
        st.dataframe(
            pd.DataFrame([
                {"日期": "2026-11-27", "内容": "首版原型：课程—岗位匹配 + 学习路径", "操作": "系统"},
                {"日期": "2026-12-02", "内容": "课程库扩至 30 门、岗位库扩至 15 个", "操作": "系统"},
                {"日期": "2026-12-02", "内容": "接入三城人社局公开招聘公告 3855 条", "操作": "系统"},
                {"日期": "2026-12-02", "内容": "排课改为一步前瞻，修复累计分超 100", "操作": "系统"},
                {"日期": "2026-12-02", "内容": "新增 HTML 诊断报告与数据来源页", "操作": "系统"},
            ]),
            use_container_width=True,
            hide_index=True,
            height=220,
        )

with right:
    with st.container(border=True):
        st.markdown("#### 导出与合规")
        st.download_button(
            "⬇ 课程库 CSV",
            courses.to_csv(index=False).encode("utf-8-sig"),
            file_name="课程库.csv", mime="text/csv", use_container_width=True,
        )
        st.download_button(
            "⬇ 岗位库 CSV",
            jobs.to_csv(index=False).encode("utf-8-sig"),
            file_name="岗位库.csv", mime="text/csv", use_container_width=True,
        )
        if len(tri):
            st.download_button(
                "⬇ 三城岗位明细 CSV",
                tri.to_csv(index=False).encode("utf-8-sig"),
                file_name="三城岗位明细.csv", mime="text/csv", use_container_width=True,
            )

st.markdown(
    '<div class="note" style="margin-top:10px">'
    '<b>数据来源</b>：课程与岗位能力编码为课题组依据公开培养方案与招聘公告整理；'
    '三城岗位数据来自上海市、北京市、郑州市人社局公开招聘公告（notice_url 字段可逐条回溯）。<br>'
    '<b>已知局限</b>：① 岗位样本以北京为主（约 91%），跨城市比较需加权或说明代表性；'
    '② 能力编码由人工判定，尚未做双人独立编码与一致性检验；'
    '③ 匹配度衡量的是课程体系覆盖度，不等于就业结果。'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="footer">数途智能匹配系统 · 课程能力模型 × 岗位需求分析 × 学习路径规划</div>',
    unsafe_allow_html=True,
)
