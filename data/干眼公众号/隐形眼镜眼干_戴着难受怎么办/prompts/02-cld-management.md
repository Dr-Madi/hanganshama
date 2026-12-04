# 02-cld-management

- 目标路径：imgs/02-cld-management.png
- 案例 ID：canghe-article-scientific
- 类型：流程图
- 比例：竖版约 3:4
- 生成参数：model=gpt-image-2.5-sunburst, size=auto, quality=auto, n=1，带案例参考样图（images/edits）
- 来源核对：参考文献[1] TFOS CLD Executive Summary（PMC 全文及 Figure 2 管理流程图）：Bothersome symptoms or comfortable wearing time less than desired → Self-reduction of wearing time 分支；Eliminate co-existing factors；Fix suboptimal contact lens factors；Change care solution / daily disposable；Adjust replacement frequency；Change lens design and/or material；Tear supplementation（lubricating / wetting drops 等）；Topical medication 等；Improve environment；Discontinuation → Change method of correction。配图需求清单为该图的简化中文版，三处“仍不满意时”对应原图的重新评估判断框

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

## 本图内容（流程图，竖版约 3:4，白底科学图解）

自上而下的纵向流程图，展示戴镜不适的处理思路。顶部一个判断框（菱形或带尖角的框），下接一条主干，主干上依次排列三个分色步骤卡片（同一青绿色系由浅到深），卡片之间用向下细箭头连接，箭头旁标“仍不满意时”；第三个卡片之后再一个向下细箭头（也标“仍不满意时”）接一个圆角终点框。顶部判断框右侧引出一条细分支到一个小框“戴镜者自己缩短戴镜时间”。不画人物、不画商品包装或品牌，可在顶部判断框旁放一个简洁线条的隐形眼镜小图标。箭头表示“处理可以往下一步走”，不是病情发展。底部一条通栏浅灰提示条。

## 图中文字（逐字，仅此这些）
- 顶部标题：戴镜不适怎么处理：一步一步排查和调整
- 顶部判断框：戴镜时不舒服，或舒适戴镜时间不够
- 分支小框：戴镜者自己缩短戴镜时间
- 步骤卡片 1 标题：先排查其他原因
  - 处理眼睑、过敏、眼表等其他问题
- 步骤卡片 2 标题：调整镜片和护理
  - 修复镜片本身的问题
  - 换护理液，或改戴日抛
  - 调整更换周期
  - 换镜片设计或材料
- 步骤卡片 3 标题：处理眼部和环境
  - 补充泪液，如润滑或润湿滴眼液
  - 医生评估后的其他治疗
  - 改善周围环境
- 卡片 1→2、2→3、3→终点框 三处箭头标签（相同）：仍不满意时
- 终点框：换一种视力矫正方式，如框架眼镜
- 底部提示条：每一步需由眼科医生或验配人员评估，效果因人而异
- 底部小字：数据来源：参考文献[1]


## 约束
- 图中所有文字只用简体中文，逐字使用上面的文字清单，不增加、不删减、不改写任何文字，无错别字；不加任何数字、编号或清单以外的文字。
- 这是概念示意，不冒充真实影像；眼部只用简洁线条示意。
- 不画真实人脸、人物、Logo、二维码、商品包装、品牌；不画红肿、血丝、仿真病变或惊悚画面。
- 不把相关画成因果；箭头不表示病情发展。
- 参考样图只学习其配色、线条、分区标注与信息层次，样图里的英文、内容和结论一律不照搬。
