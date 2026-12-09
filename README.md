# 函干啥嘛 · 干眼科普工作流

个人公众号「函干啥嘛」的干眼主题稿件和写作规范。写稿和配图由两个 Claude 云端定时任务完成，产物先写进私有仓库 personal-workbench；作者电脑上的计划任务再把配好图的文章同步到本仓库，生成公开的粘贴版网页：

| 任务 | 台北时间 | 做什么 |
|---|---|---|
| 写稿 | 周一、三、五 07:37 | 按选题清单和风格洗牌袋写一篇，写好配图需求，提交到 `data/干眼公众号/` |
| 配图 | 周一、三、五 11:00 | 生成封面和正文配图，推送后发通知 |
| 同步（作者电脑） | 周一、三、五 11:40，错过则开机补跑 | `tools/sync_from_workbench.py`：复制配好图的文章，渲染 `paste.html` 和首页，推送到 Pages |

函干啥嘛是未认证的个人号，没有草稿箱接口。作者打开 https://dr-madi.github.io/hanganshama/ ，点进文章后「复制正文」，粘贴到公众号编辑器，人工审读后手动发表。

## 目录

- `data/干眼公众号/`：选题清单、风格记录、封面轮换，以及每篇文章的目录（正文、配图需求、`imgs/`、`paste.html`）
- `skills/bailongmen-dry-eye/`：函干啥嘛适配层（干眼选题、三种风格、品牌约束、排版脚本）
- `skills/wechat-medical-writer/`：沿用的医学证据约束、科学图约束和排版脚本 `render_yihui.py`
- `skills/content-research-writer/`：通用写作流程（MIT，见其 LICENSE 和 UPSTREAM.md）
- `tools/sync_from_workbench.py`：同步脚本，用法 `python tools/sync_from_workbench.py <personal-workbench 目录> [--dry-run]`；`--dry-run` 只在本地生成，不拉取、不提交
- `gallery/`：所用排版、封面和配图风格的案例（`styles.json`）和样图，来源见 `gallery/THIRD_PARTY_NOTICES.md`

## 本地排版

```
python skills/bailongmen-dry-eye/scripts/render_bailongmen.py <文章.md> gallery/styles.json <输出.html> --layout layout-current --preview
```

可选排版：`layout-yihui-interview`（问答稿）、`layout-current`、`layout-yihui-sakura`、`layout-yihui-mint`、`layout-yihui-lavender`。

文章只做健康科普，不替代面诊；不推荐具体品牌、商品或机构。

## 小红书与抖音图文包

每次电脑同步已配齐图的公众号文章时，会同时调用 `tools/generate_social.py`，生成：

- `social.html`：小红书 / 抖音切换、复制标题和正文、查看来源及下载。
- `social/xiaohongshu/`：1080 × 1440（3:4）PNG 图卡。
- `social/douyin/`：1080 × 1920（9:16）PNG 图卡。
- `social/xiaohongshu.zip`、`social/douyin.zip`：按编号排列的图卡、文案、来源和 `originals/` 公众号原图。
- `social/*.txt`：纯文本文案与引用来源；`manifest.json` 用于输入指纹及增量生成。

首页每篇文章旁边提供公众号、小红书和抖音入口。图卡完整嵌入公众号原图，等比缩放而不裁切医学标签；不调用生图服务，不修改原图，不生成视频，不登录或自动发布到社交平台。

文案通过规则提取原稿的完整结论段，保留「可能」「但」等限定语并带回引用，不调用语言模型改写。文案署名为「整理：函哥」。小红书和抖音文案末尾附上公众号原文的全部「参考文献」，保留原编号和顺序，采用精简格式（第一作者等. 标题. 期刊/出处, 年份.），去掉网址、长作者名单和访问日期；带链接的完整文献保留在 `social/*.sources.txt`、下载包的 `来源.txt` 和页面的「公众号原文参考文献」中。文案（含参考文献）整体控制在 1000 字以内，超出时从后往前整条去掉要点，不在句中截断。它是供人工编辑的初稿，不保证平台发布审核通过，也没有重新独立核验原稿医学来源。必须由本人审读医学表述与图中文字、补充本人判断，并按平台要求开启 AI 内容声明后再手动发布。

依赖与手动生成：

```powershell
python -m pip install -r tools/requirements.txt
python tools/generate_social.py
python tools/sync_from_workbench.py <personal-workbench目录> --dry-run --refresh
python -m unittest discover -s tools -p "test_*.py" -v
```

`--refresh` 重新渲染已存在的公众号页面，用于更新导航；`--dry-run` 只在本地生成，不拉取、不提交、不推送。中文字体依次尝试 Windows 微软雅黑 / 黑体、Linux Noto Sans CJK 和 macOS 苹方。缺图、图片解码失败或引用不闭环时，该篇不会生成新的两平台图文包；其余公众号文章同步不受影响。
