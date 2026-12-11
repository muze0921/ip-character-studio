# 画风库

S2 收集画风偏好、S3 出小样时使用。每类给出「给用户看的白话」+「写进提示词的关键词」+「注意」。

## 重要前提

全部画风都输出**平面图像**。其中「毛绒毛毡」「黏土潮玩」「CG 渲染」三类视觉上有立体感，属于伪立体平面渲染，**不是 3D 模型，不能导出 obj/glb**。这一点在用户选择时必须说明一次，之后不必反复强调。

---

## 1. 手绘平涂

- 白话：干净线条 + 扁平色块，插画感强，最像"画出来的"
- 关键词：`2D illustration, clean line art, flat color, cel shading minimal, hand-drawn cartoon`
- 适合：头像、表情包、公众号配图、周边贴纸
- 注意：线条粗细要固定，否则多张图线条风格会飘

## 2. 厚涂插画

- 白话：有笔触、有光影、颜色厚重，像美术书里的插画
- 关键词：`painterly illustration, visible brush strokes, rich lighting, semi-realistic rendering, warm color grading`
- 适合：封面、海报、品牌主视觉
- 注意：厚涂对特征保真度较低，九宫格容易每张脸都不一样，做系列图时建议改用手绘或伪立体

## 3. 日系清新

- 白话：赛璐璐上色、色调柔和、有空气感
- 关键词：`anime style, cel shading, soft pastel palette, clean outlines, airy lighting, Japanese illustration`
- 适合：二次元人设、社交头像
- 注意：容易被带成"通用二次元脸"，标志特征要写得更具体

## 4. 国潮插画

- 白话：东方纹样 + 朱红石绿这类传统配色，版画感
- 关键词：`Chinese guochao illustration, oriental patterns, vermilion and jade green palette, woodblock texture, decorative linework`
- 适合：食品、茶、文创、节庆物料
- 注意：背景纹样容易抢主体，主体占比要写清

## 5. 毛绒毛毡质感

- 白话：毛茸茸的，像羊毛毡手作，暖乎乎的
- 关键词：`needle felted wool texture, fuzzy plush surface, soft fiber detail, tactile handmade look, studio soft light, flat 2D image`
- 适合：宠物类 IP、手作品牌、治愈系内容
- 注意：**视觉立体但是平面图**；毛发细节多，小尺寸输出会糊，建议出图尺寸不低于 1024

## 6. 黏土潮玩渲染（伪立体）

- 白话：像盲盒手办、黏土捏的，圆润有光泽
- 关键词：`clay render style, blind box toy figure, smooth matte clay material, soft studio lighting, subtle subsurface scattering, product photography of a vinyl toy, 2D image not 3D model`
- 适合：潮玩、个人 IP 立体化观感、周边打样预览
- 注意：最容易被误认为"能出 3D 模型"，选之前必须说明；出图时强调"单一角色、正面、干净背景"以便后续一致性

## 7. CG 概念插画

- 白话：电影级光影、质感细，像游戏角色设定
- 关键词：`CG concept art, cinematic lighting, high detail, dramatic rim light, game character design sheet`
- 适合：游戏、影视、硬核品牌
- 注意：细节越多越难保持一致，做系列图时要把"简化到什么程度"写进锁定段

## 8. 简约矢量

- 白话：几何化、扁平、像 logo，放大缩小都清楚
- 关键词：`flat vector illustration, geometric shapes, minimal detail, bold silhouette, brand mascot style, limited palette`
- 适合：logo、吉祥物、印刷品、小尺寸图标
- 注意：特征要极度精简，只保留 1–2 个识别点，否则不像矢量

---

## 组合建议（出三张小样时）

| 组合 | 三张风格 | 适合谁 |
|---|---|---|
| 甲 | 手绘平涂 / 黏土潮玩渲染 / 厚涂插画 | 大多数用户，差异最大 |
| 乙 | 日系清新 / 毛绒毛毡质感 / CG 插画 | 二次元或宠物类 |
| 丙 | 国潮插画 / 简约矢量 / 手绘平涂 | 品牌、文创、商用 |
| 丁 | 黏土潮玩渲染 / 毛绒毛毡质感 / 手绘平涂 | 明确要"立体感"的用户 |

同一组里不要出现两个近亲（如日系清新 + CG 插画 + 厚涂），差异不够等于没选择。

## 特征与画风的兼容性提醒

- 极细的花纹、渐变发色在**简约矢量**里会被简化掉 → 提醒用户
- 复杂配饰在**二头身**下会变成糊块 → 建议简化
- **厚涂 / CG** 做九宫格一致性最差 → 建议系列图切到手绘或黏土
- **毛绒毛毡**做纯色大背景效果最好，复杂背景会脏