# 数途 · 课程—能力—岗位匹配系统

把「学过什么课」映射到「能干什么岗」：基于 9 个能力维度，算匹配度、找能力缺口、
给补修路径；需求侧用人社局公开招聘公告观察真实的数学类岗位结构。

---

## 快速开始

双击 `启动.bat`（首次会建虚拟环境并装依赖，1–2 分钟）。

手动启动：

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

---

## 目录结构

```
数途/
├── app.py                  主程序（Streamlit）
├── 启动.bat                一键启动
├── requirements.txt
│
├── data/                   数据（app 只读这里）
│   ├── courses.csv         课程表：15 门课 × 9 个能力维度（0–3 级）
│   ├── jobs.csv            目标岗位：15 个岗位 × 需求能力 + 薪资
│   ├── jobs_tri_city.csv   需求侧主数据：数学类岗位公告（约 3,900 条）
│   ├── jobs_representative.csv  代表性岗位样本：18 类岗位各一条
│   └── backup/             历史备份
│
├── scripts/                分析脚本（不进主流程）
│   ├── merge_jobs.py       打标、过滤、并入 jobs_tri_city.csv
│   ├── make_representative.py  按岗位类型去重 → jobs_representative.csv
│   └── screenshot.py       给运行中的 app 截图（需先启动服务）
│
└── crawler/                爬虫（独立运行，产出给 scripts/merge_jobs.py 用）
    ├── crawl_jobs.py       采集人社局招聘公告
    ├── discover.py         探查站点入口
    ├── 运行.bat            双击抓取
    ├── requirements.txt
    └── data/crawled_jobs.csv
```

> **爬虫是独立可运行的子项目**：自带 `.venv` 和启动脚本，不依赖主程序的依赖。
> 抓完数据后回到根目录跑 `scripts/merge_jobs.py`，才会进入 app 使用的
> `data/jobs_tri_city.csv`。

**数据流**：

```
crawl_jobs.py  ──> crawled_jobs.csv（原始）
                        │
                merge_jobs.py（打方向/匹配类型标签，丢弃与数学无关的）
                        │
                        ▼
                 jobs_tri_city.csv ──> app.py 的需求侧分析
                        │
            make_representative.py（741 个岗位名归并为 18 类）
                        ▼
              jobs_representative.csv ──> app.py 的代表性岗位样本
```

---

## 数据口径（写论文/申报书时照抄这段）

- **来源**：各地人力资源和社会保障局公开发布的事业单位公开招聘公告，
  每条记录保留 `notice_url` 可回溯到原文。
- **岗位粒度**：一条记录 = 公告附件岗位表里的一行，不是"一个招聘名额"。
  `招聘人数` 单列，汇总时注意区分。
- **匹配类型**：`核心：数学`（专业要求含数学/数理/概率/运筹）、
  `相关：统计/数据`（含统计/数据/计算机/金融等）。与数学无关的岗位已剔除。
- **方向**：教学/教师、统计/审计、管理/行政、数据/算法/AI、科研、其他。
- **学历**：统一为 本科 / 硕士 / 博士 / 大专 / 未注明 五档。
- **城市**：北京、郑州、上海、广州、深圳、杭州。**北京占约 89%，城市间比较需谨慎**。

---

## 脚本用法

```bash
# 采集（默认三个城市、每城 1 页）
python scripts/crawl_jobs.py --cities 上海 广州 深圳 杭州 --pages 3 --limit 40

# 并入主数据（会先看备份，不会删原有行）
python scripts/merge_jobs.py

# 重新生成代表性样本
python scripts/make_representative.py

# 截图（先启动 app，默认 8533 端口）
python scripts/screenshot.py 截图.png 需求侧
```

---

## 已知限制

1. **城市样本极不均衡**：北京 89%，杭州/南京样本量只有个位数，城市间占比不可直接比较。
2. **覆盖城市不全**：武汉的招聘走"网上报名"系统、未发布可抓公告；成都有反爬（412）。
3. **岗位名归一化是规则匹配**：741 个名称归并到 18 类，长尾仍有约 250 条归入"其他"。
4. **附件解析的学历/专业字段缺失率较高**：走"正文正则"兜底的记录拿不到这两个字段。
