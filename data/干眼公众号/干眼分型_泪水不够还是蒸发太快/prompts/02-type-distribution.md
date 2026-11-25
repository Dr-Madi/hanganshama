# 02-type-distribution 绘图记录

- 目标路径：imgs/02-type-distribution.png
- 案例 ID：canghe-article-scientific（沿用其背景 #FAFAFA、深灰文字 #1E293B / #475569、蓝 #3B82F6 与琥珀 #F59E0B 系分色、青绿 #0D9488 强调和精细线条）
- 类型：数据图（代码绘制，未调用生图模型）
- 数据：79 / 57 / 23 人（共 159 人，224 名干眼患者中可明确分型者）；86% = (79+57)/159 ≈ 85.5%，与原文摘要一致
- 条长：按数值等比，79 人对应 4.6 英寸，其余按 v/79 缩放
- 比例与尺寸：8 × 4.6 英寸 × 200 dpi = 1600 × 920 像素，保存时等比缩放到宽 1536
- 字体：Noto Sans CJK SC Regular / Bold（notofonts/noto-cjk，Sans/OTF/SimplifiedChinese）
- 图中文字：与 配图需求.md 清单逐字一致（底部小字分两行排）
- 来源核对：参考文献[4] Lemp MA, et al. Cornea 2012;31(5):472-478（PubMed 摘要）：10 sites in EU and US；224 subjects classified with DED，159 classified into 1 of 3 categories：79 only MGD，23 purely aqueous deficient，57 both；86% demonstrated signs of MGD；回顾性研究。仅读取摘要。
- 运行：python3.13 draw_02.py <字体目录> <输出文件>

## 绘图脚本

```py
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle

font_dir, out = sys.argv[1], sys.argv[2]
REG = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Regular.otf")
BOLD = fm.FontProperties(fname=f"{font_dir}/NotoSansCJKsc-Bold.otf")

BG, TXT, LBL = "#FAFAFA", "#1E293B", "#475569"
YEL, YEL_E = "#FDE68A", "#F59E0B"     # 浅黄（Structure Amber 系）
BLU, BLU_E = "#BFDBFE", "#3B82F6"     # 浅蓝（Pathway 2 Blue 系）
TEAL = "#0D9488"

rows = [("只有睑板腺功能障碍", 79, "79 人"),
        ("睑板腺功能障碍 + 泪液缺乏", 57, "57 人"),
        ("单纯泪液缺乏", 23, "23 人")]

W, H = 8.0, 4.6  # 英寸；200 dpi → 1600 x 920
plt.rcParams["hatch.linewidth"] = 3.0
plt.rcParams["hatch.color"] = BLU
fig = plt.figure(figsize=(W, H), dpi=200, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

ax.text(0.45, H - 0.45, "159 名明确分型的干眼患者", fontproperties=BOLD, fontsize=19, color=TXT, va="center")
ax.plot([0.45, W - 0.45], [H - 0.82, H - 0.82], color="#CBD5E1", lw=0.8)

x0, maxlen = 0.45, 4.6          # 条起点与 79 人对应的长度（英寸）
bar_h, gap = 0.42, 0.98
ytop = H - 1.55
for i, (lab, v, vlab) in enumerate(rows):
    y = ytop - i * gap
    ax.text(x0, y + 0.36, lab, fontproperties=REG, fontsize=12.5, color=TXT, va="bottom")
    L = maxlen * v / 79
    if i == 0:
        ax.add_patch(Rectangle((x0, y - bar_h / 2), L, bar_h, fc=YEL, ec=YEL_E, lw=1))
    elif i == 2:
        ax.add_patch(Rectangle((x0, y - bar_h / 2), L, bar_h, fc=BLU, ec=BLU_E, lw=1))
    else:
        ax.add_patch(Rectangle((x0, y - bar_h / 2), L, bar_h, fc=YEL, ec="none"))
        ax.add_patch(Rectangle((x0, y - bar_h / 2), L, bar_h, fc="none", ec=BLU, hatch="////", lw=0))
        ax.add_patch(Rectangle((x0, y - bar_h / 2), L, bar_h, fc="none", ec=YEL_E, lw=1))
    ax.text(x0 + L + 0.12, y, vlab, fontproperties=BOLD, fontsize=13, color=TXT, va="center")




# 数字卡
cx, cy, cw, ch = 5.95, ytop - 1.55, 1.6, 1.9
ax.add_patch(FancyBboxPatch((cx, cy), cw, ch, boxstyle="round,pad=0,rounding_size=0.16",
                            fc="#F0FDFA", ec=TEAL, lw=1.4))
ax.text(cx + cw / 2, cy + ch * 0.62, "86%", fontproperties=BOLD, fontsize=34, color=TEAL, ha="center", va="center")
ax.text(cx + cw / 2, cy + ch * 0.25, "有睑板腺功能障碍表现", fontproperties=REG, fontsize=10.5, color=TXT, ha="center", va="center")

ax.plot([0.45, W - 0.45], [0.78, 0.78], color="#CBD5E1", lw=0.8)
ax.text(0.45, 0.52, "欧美 10 个临床中心的门诊回顾性研究（2012 年），224 名干眼患者中 159 人可明确分型，不代表国内或普通人群。",
        fontproperties=REG, fontsize=8.6, color=LBL, va="center")
ax.text(0.45, 0.25, "数据来源：参考文献[4]", fontproperties=REG, fontsize=8.6, color=LBL, va="center")
fig.savefig(out, dpi=200, facecolor=BG)
```
