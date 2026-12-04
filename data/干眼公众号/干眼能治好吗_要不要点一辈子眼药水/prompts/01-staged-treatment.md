# 01-staged-treatment

- 目标路径：imgs/01-staged-treatment.png
- 案例 ID：canghe-article-scientific
- 类型：流程图
- 比例：横版约 4:3
- 生成参数：model=gpt-image-2.5-sunburst, size=auto, quality=auto, n=1，带案例参考样图（images/edits）
- 来源核对：参考文献[1] AAO Dry Eye Syndrome PPP（2023）全文 PDF，Table 3 Staged management（转载自参考文献[4] TFOS DEWS II）：Step 1–4 各项、“If the above options are inadequate consider”、表注（严重程度和病因决定选择；同一级可同时用多项）均与清单一致

## 完整提示词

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

## 本图内容（流程图，横版约 4:3，白底科学图解）

用四级台阶展示干眼的分级治疗思路。构图：从左下到右上的四级简洁台阶，每级台阶上方一张分色信息卡（第一级最浅，往上颜色逐级稍深，用同一青绿色系），卡片里是该级的标题和要点（要点用小圆点列表）；相邻台阶之间用细箭头连接，箭头旁标注“效果不够时再考虑”。台阶不画人物、不画药瓶或商品包装，可在第一级旁放一个简洁线条的眼睛小图标。底部用一条通栏浅灰提示条写三条说明。四张卡片文字较多，卡片要足够大、字要清晰。

## 图中文字（逐字，仅此这些）
- 顶部标题：干眼分级治疗：从简单方法开始，效果不够再往上加
- 第一级卡片标题：第一级
  - 了解病情、治疗方法和预后
  - 调整周围环境
  - 找出并调整引起眼干的用药
  - 人工泪液
  - 眼睑清洁和热敷
- 第二级卡片标题：第二级
  - 不含防腐剂的人工泪液
  - 泪点栓塞、湿房镜
  - 睡前用眼膏
  - 在医院做睑板腺加热和挤压
  - 医生开具的抗炎或免疫调节滴眼液
- 第三级卡片标题：第三级
  - 口服促进分泌的药物
  - 血清类、富血小板血浆滴眼液
  - 治疗用的角膜接触镜
- 第四级卡片标题：第四级
  - 较长时间使用糖皮质激素滴眼液
  - 羊膜移植
  - 手术封闭泪点等手术方法
- 台阶间箭头标签（三处相同）：效果不够时再考虑
- 底部提示条三条：
  - 从哪一级开始、选几项，由严重程度和病因决定
  - 同一级里可以同时用多种方法
  - 第二级起的大部分方法需眼科医生评估后使用
- 底部小字：数据来源：参考文献[1][4]


## 约束
- 图中所有文字只用简体中文，逐字使用上面的文字清单，不增加、不删减、不改写任何文字，无错别字；不加任何清单以外的文字或数字（台阶上不要写 1、2、3、4 之类额外编号）。
- 这是概念示意，不冒充真实影像；眼部只用简洁线条示意。
- 不画真实人脸、人物、Logo、二维码、药瓶、商品包装、品牌；不画仿真病变或惊悚画面。
- 不把相关画成因果；箭头只表示“治疗可以往上加”，不是病情发展，不画成必然逐级加重的病程。
- 参考样图只学习其配色、线条、分区标注与信息层次，样图里的英文、内容和结论一律不照搬。
