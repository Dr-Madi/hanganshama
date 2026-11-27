# 01-blink-rate

- 目标路径：imgs/01-blink-rate.png
- 案例 ID：canghe-article-scientific（视觉沿用：近白底 #FAFAFA、精细线条、分区标注、Teal #0D9488 强调色）
- 类型：数据图（代码绘制，不经图像生成模型）
- 比例：约 5:3；画布 16×9.6 英寸 @200dpi（3200×1920，即约 1600 宽 ×2 倍），保存后等比缩放到宽 1536
- 数据：研究一 用电脑前静息 18.4、看电脑屏幕阅读 3.6；研究二（办公室职员）放松时 22、读纸质书 10、看电脑屏幕阅读 7（次/分钟）。核对来源：参考文献[3] TFOS Lifestyle 数字环境报告全文（City Research Online 开放获取 PDF）第 4 节 “Reduced blink rate …” 段落，原文引用其文献 [360] 与 [178]。
- 两个分区各自一套坐标（0–25，刻度 5），柱长严格按数值；屏幕相关柱子用 Teal，其他用浅蓝 #BFD3E6；无置信区间（来源未给出）。
- 字体：Noto Sans CJK SC Regular / Bold（notofonts/noto-cjk，Sans/OTF/SimplifiedChinese）
- 运行：python3.13 draw_01.py <字体目录> <输出文件>

```python
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Ellipse, Circle

font_dir, out = sys.argv[1], sys.argv[2]
REG = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Regular.otf")
BOLD = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Bold.otf")

BG, TXT, LAB, GRID = "#FAFAFA", "#1E293B", "#475569", "#CBD5E1"
TEAL, OTHER = "#0D9488", "#BFD3E6"

W, H = 16.0, 9.6
fig = plt.figure(figsize=(W, H), dpi=200, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

# title + line-eye icon
ax.text(1.75, H - 0.85, "盯着屏幕时，眨眼明显变少", fontproperties=BOLD, fontsize=30, color=TXT, va="center")
ex, ey = 1.0, H - 0.85
ax.add_patch(Ellipse((ex, ey), 0.95, 0.5, fill=False, lw=2.2, ec=TEAL))
ax.add_patch(Circle((ex, ey), 0.15, fill=False, lw=2.2, ec=TEAL))
ax.text(W - 0.6, H - 0.9, "次/分钟", fontproperties=REG, fontsize=15, color=LAB, ha="right", va="center")

panels = [
    ("研究一", [("用电脑前静息", 18.4, False), ("看电脑屏幕阅读", 3.6, True)], 0.6),
    ("研究二（办公室职员）", [("放松时", 22, False), ("读纸质书", 10, False), ("看电脑屏幕阅读", 7, True)], 8.2),
]
VMAX = 25.0
pw, ptop, pbot = 7.2, H - 1.75, 1.55
for title, bars, x0 in panels:
    ax.add_patch(FancyBboxPatch((x0, pbot), pw, ptop - pbot, boxstyle="round,pad=0,rounding_size=0.18",
                                fc="white", ec=GRID, lw=1.4))
    ax.add_patch(FancyBboxPatch((x0, ptop - 0.75), pw, 0.75, boxstyle="round,pad=0,rounding_size=0.18",
                                fc="#F0F4F8", ec=GRID, lw=1.4))
    ax.text(x0 + 0.35, ptop - 0.375, title, fontproperties=BOLD, fontsize=19, color=TXT, va="center")
    lab_w = 2.35
    bx0 = x0 + 0.3 + lab_w
    bw = pw - 0.3 - lab_w - 0.95  # length available for VMAX
    axis_y0, axis_y1 = pbot + 0.85, ptop - 1.05
    # gridlines + tick labels
    for t in (0, 5, 10, 15, 20, 25):
        gx = bx0 + bw * t / VMAX
        ax.plot([gx, gx], [axis_y0 - 0.05, axis_y1 + 0.05], color=GRID, lw=0.9, ls=(0, (3, 3)) if t else "-", zorder=1)
        ax.text(gx, axis_y0 - 0.32, str(t), fontproperties=REG, fontsize=12, color=LAB, ha="center", va="center")
    n = len(bars)
    slot = (axis_y1 - axis_y0) / n
    bh = min(0.62, slot * 0.55)
    for i, (lab, v, screen) in enumerate(bars):
        cy = axis_y1 - slot * (i + 0.5)
        L = bw * v / VMAX
        ax.add_patch(plt.Rectangle((bx0, cy - bh / 2), L, bh, fc=TEAL if screen else OTHER, ec="none", zorder=2))
        ax.text(bx0 - 0.15, cy, lab, fontproperties=BOLD if screen else REG, fontsize=15,
                color=TXT, ha="right", va="center")
        vs = f"{v:g}"
        ax.text(bx0 + L + 0.12, cy, vs, fontproperties=BOLD, fontsize=17,
                color=TEAL if screen else TXT, ha="left", va="center", zorder=3)

ax.text(0.6, 1.0, "两项研究分别测量，数值不宜直接相互比较", fontproperties=REG, fontsize=14, color=LAB, va="center")
ax.text(0.6, 0.5, "数据来源：参考文献[3]", fontproperties=REG, fontsize=14, color=LAB, va="center")
fig.savefig(out, dpi=200, facecolor=BG)
```
