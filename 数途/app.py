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
DIMS = [c for c in courses.columns if c not in ["课程", "类别"]]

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
    "数理统计": ["概率论"],
    "数值分析": ["数学分析", "高等代数"],
    "运筹学": ["高等代数"],
    "数学建模": ["数学分析", "高等代数", "概率论"],
    "机器学习": ["概率论", "数理统计", "Python程序设计"],
    "深度学习": ["机器学习"],
    "时间序列分析": ["概率论", "数理统计"],
    "回归分析": ["概率论", "数理统计"],
    "图论": ["离散数学"],
    "实变函数": ["数学分析"],
    "复变函数": ["数学分析"],
    "数据库原理": ["数据结构"],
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
    "数据结构": ["数据结构", "算法设计", "复杂度分析"],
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

stu_df = courses[courses["课程"].isin(selected)][DIMS].fillna(0)
course_score = (
    stu_df.to_numpy(dtype=float).max(axis=0)
    if len(stu_df) > 0
    else np.zeros(len(DIMS))
)
self_arr = np.array([self_rating[d] for d in DIMS], dtype=float)
stu = np.clip(np.maximum(course_score, self_arr), 0, 3)


def calc_score(need, ability):
    w = np.array(need, dtype=float)
    if np.sum(w) == 0:
        return 100.0
    return round(min(float(np.sum(w * ability) / np.sum(w * 3) * 100), 100), 1)


def calc_gap(need, ability):
    w = np.array(need, dtype=float)
    return int(np.sum(np.maximum(w - ability, 0) > 0))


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
                sug = courses[courses[dim] > 0]["课程"].tolist()[:3]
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
    candidates = courses[~courses["课程"].isin(selected)].copy()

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
                    "匹配度提升", format="+%.1f 分"
                )
            },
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

if len(gap_df) == 0:
    st.success("当前能力已满足岗位要求，无需额外排课！")
else:
    max_per_term = st.slider("每学期最多选几门补修课", 1, 5, 3)
    start_term = st.selectbox(
        "从哪个学期开始排",
        ["大三上", "大三下", "大四上", "大四下"],
        index=0,
    )

    w = need
    total_w = np.sum(w * 3)
    candidates = courses[~courses["课程"].isin(selected)].copy()
    sim_ability = stu.copy()

    course_gain = {}
    for _, c in candidates.iterrows():
        cvec = c[DIMS].to_numpy(dtype=float)
        new_ability = np.clip(np.maximum(sim_ability, cvec), 0, 3)
        gain = np.sum(w * (new_ability - sim_ability)) / total_w * 100
        course_gain[c["课程"]] = round(gain, 1)

    scheduled = set()
    schedule = []
    term_order = ["大三上", "大三下", "大四上", "大四下"]
    start_idx = term_order.index(start_term)
    current_term_idx = start_idx

    remaining = [
        c for c in candidates["课程"].tolist() if course_gain[c] > 0
    ]

    while remaining and current_term_idx < len(term_order):
        term = term_order[current_term_idx]
        term_courses = []

        selectable = []
        for c in remaining:
            prereqs = PREREQ.get(c, [])
            if all(p in selected or p in scheduled for p in prereqs):
                selectable.append(c)

        selectable.sort(key=lambda x: course_gain[x], reverse=True)
        term_courses = selectable[:max_per_term]

        if term_courses:
            for c in term_courses:
                scheduled.add(c)
                remaining.remove(c)
                cvec = courses[courses["课程"] == c][DIMS].to_numpy(dtype=float)[0]
                sim_ability = np.clip(np.maximum(sim_ability, cvec), 0, 3)

            schedule.append(
                {
                    "学期": term,
                    "课程": "、".join(term_courses),
                    "门数": len(term_courses),
                    "累计提升": "+%.1f 分"
                    % sum(course_gain[c] for c in term_courses),
                }
            )
        else:
            schedule.append(
                {
                    "学期": term,
                    "课程": "（先修课未满足，跳过）",
                    "门数": 0,
                    "累计提升": "—",
                }
            )

        current_term_idx += 1

    if schedule:
        sched_df = pd.DataFrame(schedule)

        with st.container(border=True):
            st.dataframe(
                sched_df,
                use_container_width=True,
                hide_index=True,
            )

        final_ability = sim_ability
        final_score = calc_score(need, final_ability)
        st.success(
            "按此规划修完所有课程后，匹配度预计从 %.1f 分 提升到 %.1f 分（+%.1f 分）"
            % (score, final_score, round(final_score - score, 1))
        )

        csv_data = sched_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="下载选课规划（CSV）",
            data=csv_data,
            file_name="选课规划_%s.csv" % job_name,
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.warning("没有可安排的课程，请检查选课条件")

# =========================================================
# 导出诊断报告
# =========================================================
section_header("导出诊断报告", "将当前岗位的能力缺口导出为 CSV，方便复盘或与老师沟通。")

if len(gap_df) > 0:
    report_df = gap_df.copy()
    report_df.insert(0, "目标岗位", job_name)
    csv_data = report_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="下载诊断报告（CSV）",
        data=csv_data,
        file_name="岗位匹配诊断_%s.csv" % job_name,
        mime="text/csv",
        use_container_width=True,
    )
    st.caption("提示：CSV 可用 Excel 打开，中文不会乱码")
else:
    st.info("当前没有能力缺口，无需导出报告")

st.markdown(
    '<div class="footer">数途智能匹配系统 · 课程能力模型 × 岗位需求分析 × 学习路径规划</div>',
    unsafe_allow_html=True,
)