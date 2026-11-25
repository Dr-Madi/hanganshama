# 03-type-to-treatment 提示词 v2

- 目标路径：imgs/03-type-to-treatment.png
- 案例 ID：canghe-article-scientific（参考样图为该案例 preview）
- 类型：流程图
- 比例：约 3:4 竖版
- 模型参数：size=auto，quality=auto，n=1，images/edits 附案例样图
- 改动原因：首版把“脂质”写成“脂原”，且左框眼睑示意偏红；v2 增加错字与配色约束

## 完整提示词

```text
# scientific

Academic scientific illustration style for technical diagrams and processes

## Design Aesthetic

Academic scientific illustration aesthetic for biological, chemical, and technical diagrams. Clean, precise diagrams with proper labeling and clear visual flow. Educational clarity with professional polish. Textbook quality illustrations.

## Background

- Color: Off-White (#FAFAFA) or Light Blue-Gray (#F0F4F8)
- Texture: None or subtle paper grain

## Color Palette

| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Background | Off-White | #FAFAFA | Primary background |
| Primary Text | Dark Slate | #1E293B | Labels, headers |
| Label Text | Medium Gray | #475569 | Annotations |
| Pathway 1 | Teal | #0D9488 | Primary pathway |
| Pathway 2 | Blue | #3B82F6 | Secondary pathway |
| Pathway 3 | Purple | #8B5CF6 | Tertiary pathway |
| Structure | Amber | #F59E0B | Membranes, structures |
| Alert | Red | #EF4444 | Key elements |
| Positive | Green | #22C55E | Products, outputs |

## Visual Elements

- Precise labeled diagrams
- Flow arrows showing direction
- Modular components with colors
- Chemical formulas and notation
- Cross-section views
- Numbered step sequences
- Molecule and cell representations
- Process summary boxes

## Style Rules

### Do

- Use precise consistent lines
- Label all components clearly
- Show directional flow
- Include technical notation
- Create clear numbered sequences

### Don't

- Use decorative elements
- Create imprecise diagrams
- Omit important labels
- Use inconsistent styling
- Add artistic flourishes

## Best For

Biology articles, chemistry explanations, medical content, research summaries, academic writing, technical documentation, process explanations

## 本图内容（竖版约 3:4，流程图）
自上而下的分层结构图。顶部一个通栏的浅绿色“基础管理”大框，框内用 4 个简洁小图标加短语列出内容；向下用细箭头分出三个并列的侧重方向框（左浅黄、中浅蓝、右浅紫），每个框内两行短语；最底部一个通栏浅灰小框。箭头只表示“在基础管理之上按主要问题选择侧重点”，不表示病情进展、先后必然顺序或治疗效果强弱。不画药瓶包装、仪器外观或品牌，不写药名和数字。

## 图中逐字中文标签清单（只能出现这些文字）
- 图中标题：分型不同，治疗侧重点不同
- 顶部框标题：所有类型都先做好基础管理
- 顶部框内容 1：了解干眼
- 顶部框内容 2：调整环境和生活方式
- 顶部框内容 3：排查可能引起眼干的用药
- 顶部框内容 4：人工泪液、眼睑清洁和热敷
- 左框标题：和睑板腺有关
- 左框内容（两行）：第一行“优先选含脂质成分的人工泪液”；第二行“睑缘清洁、热敷、按摩，必要时医院操作治疗”
- 中框标题：泪水分泌不足
- 中框内容（两行）：第一行“中、重度可考虑泪道栓塞”；第二行“医生可能使用促进泪液分泌的药物”
- 右框标题：有明显炎症或全身免疫病
- 右框内容（两行）：第一行“中、重度伴炎症时可用免疫抑制剂”；第二行“相关专科一起治疗原发病”
- 底部通栏框：多数人几种原因叠在一起，常需要联合治疗，由眼科医生判断
- 底部小字：概念示意，依据中国干眼专家共识（2020 年）和国际泪膜与眼表协会报告整理。数据来源：参考文献[2][3][5]
（以上冒号前的位置说明不要画进图里。）

## 约束
- 图中所有文字只用简体中文，逐字使用上面清单中的文字，不增不减，短而少、无错字、无乱码；不写任何英文、拼音、数字编号或清单外文字。
- 这是概念示意，不冒充真实影像；眼部示意只用简洁线条，不画血管、红眼、仿真病变或惊悚特写。
- 不画真实人脸、Logo、二维码、商品包装、药瓶或仪器外观、品牌。
- 不把相关画成因果；不把非必然进展画成单向病程箭头。
- 特别注意错字：左框第一行必须是“优先选含脂质成分的人工泪液”，其中是“脂质”（脂肪的脂、质量的质），不是“脂原”或其他字。逐字检查所有标签。
- 左框配图只用简洁线条画眼睑和睑板腺示意，不涂红色、不画发炎或充血样外观。
```
