# 03-gland-loss-grading 绘图记录

- 目标路径：imgs/03-gland-loss-grading.png
- 案例 ID：canghe-article-scientific（沿用其背景 #FAFAFA、深灰文字 #1E293B / #475569、琥珀 #F59E0B 系分色和精细线条）
- 类型：数据图（代码绘制，未调用生图模型）
- 数据：腺体缺失（丢失）面积 < 1/3 为轻度，1/3～2/3 为中度，> 2/3 为重度
- 图形：三段为分级类别，按配图需求等宽排列；下方小眼睑示意中留白腺体比例取 20% / 50% / 80%，仅示意，分别落在各级区间内
- 比例与尺寸：8 × 4.8 英寸 × 200 dpi = 1600 × 960 像素，保存时等比缩放到宽 1536
- 字体：Noto Sans CJK SC Regular / Bold（notofonts/noto-cjk，Sans/OTF/SimplifiedChinese）
- 图中文字：与 配图需求.md 清单逐字一致（每段分级名称在上、缺失面积范围在下；底部小字分两行排）
- 来源核对：参考文献[3] 中国干眼专家共识：检查和诊断（2020年）全文，表 2「临床常用干眼诊断项目检测结果的分级标准」睑板腺红外成像一行：腺体丢失面积<1/3（轻度）、1/3~2/3（中度）、>2/3（重度）。已读全文。
- 运行：python3.13 draw_03.py <字体目录> <输出文件>

## 绘图脚本

```py
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Polygon

font_dir, out = sys.argv[1], sys.argv[2]
REG = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Regular.otf")
BOLD = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Bold.otf")

BG, TXT, LBL, LINE = "#FAFAFA", "#1E293B", "#475569", "#CBD5E1"
segs = [("轻度", "缺失面积 < 1/3", "#FEF3C7", "#F59E0B", 0.20),
        ("中度", "缺失面积 1/3～2/3", "#FDE68A", "#F59E0B", 0.50),
        ("重度", "缺失面积 > 2/3", "#FDBA74", "#EA580C", 0.80)]
# 最后一列为小示意图中留白（缺失）腺体所占比例，仅示意：分别落在 <1/3、1/3～2/3、>2/3 区间内

W, H = 8.0, 4.8  # 英寸；200 dpi → 1600 x 960
fig = plt.figure(figsize=(W, H), dpi=200, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

ax.text(0.45, H - 0.45, "红外睑板腺成像：按腺体缺失面积分级", fontproperties=BOLD, fontsize=18, color=TXT, va="center")
ax.plot([0.45, W - 0.45], [H - 0.82, H - 0.82], color=LINE, lw=0.8)

x0, total, gap = 0.45, W - 0.9, 0.06
sw = (total - 2 * gap) / 3          # 三段等宽
bar_y, bar_h = H - 2.05, 0.5
for i, (name, rng, fc, ec, miss) in enumerate(segs):
    x = x0 + i * (sw + gap)
    cx = x + sw / 2
    ax.text(cx, bar_y + bar_h + 0.22, name, fontproperties=BOLD, fontsize=15, color=TXT, ha="center", va="center")
    ax.add_patch(Rectangle((x, bar_y), sw, bar_h, fc=fc, ec=ec, lw=1.0))
    ax.text(cx, bar_y - 0.25, rng, fontproperties=REG, fontsize=12.5, color=TXT, ha="center", va="center")

    # 简笔眼睑轮廓（下缘为睑缘直线，上缘为弧线），内部浅灰竖线为腺体
    ew, eh = sw * 0.78, 1.05
    ex0, ey0 = cx - ew / 2, bar_y - 1.85
    t = np.linspace(0, 1, 80)
    top = ey0 + eh * np.sin(np.pi * t) ** 0.8
    xs = ex0 + ew * t
    poly = np.column_stack([np.r_[xs, xs[::-1]], np.r_[top, np.full_like(xs, ey0)]])
    ax.add_patch(Polygon(poly, closed=True, fc="white", ec="#64748B", lw=1.1))
    n = 14
    keep = n - round(n * miss)
    for k in range(n):
        tk = (k + 0.5) / n
        gx = ex0 + ew * tk
        gtop = ey0 + eh * np.sin(np.pi * tk) ** 0.8 - 0.1
        if k < keep and gtop > ey0 + 0.15:
            ax.plot([gx, gx], [ey0 + 0.08, gtop], color="#94A3B8", lw=2.2, solid_capstyle="round")

ax.plot([0.45, W - 0.45], [0.82, 0.82], color=LINE, lw=0.8)
ax.text(0.45, 0.56, "依据中国干眼专家共识：检查和诊断（2020 年）整理，小示意图未按比例。",
        fontproperties=REG, fontsize=9, color=LBL, va="center")
ax.text(0.45, 0.28, "数据来源：参考文献[3]", fontproperties=REG, fontsize=9, color=LBL, va="center")
fig.savefig(out, dpi=200, facecolor=BG)
```
