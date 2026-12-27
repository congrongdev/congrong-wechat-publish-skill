# 微信正文 HTML 兼容清单与标准写法

> 依据 2026-12-27 在微信公众号草稿箱的真实导入与手机预览实测，逐项回读草稿内容确认。

## 1. 微信会改写什么

| 组件 / 标签 | 微信实际行为 | 后果 | 对策 |
|---|---|---|---|
| `<style>`、`<svg>`、`<script>`、`class`、外链、锚点 | 过滤 | 样式/交互/跳转全失效 | 全内联 `style`，交互改静态呈现 |
| `<sup>` | **整标签过滤**，内容退化为普通文本 | `[1][2]` 变成正文方括号，上标从未生效 | 改用 `<span>`＋`vertical-align:super`（见 §2.2） |
| 连续多个 `<img>` | 自动包进**同一个 `<span leaf="">`** | flex 容器只剩 1 个子项，`flex:0 0 94%` 落在 span 内部图片上，横滑失效、图片竖排 | 每张图各包一层 `<section>`（见 §2.1） |
| 嵌套 `<p>`、残缺 `<p>` | 强行拆开并丢弃样式 | 手机端排版错乱、两端拉伸 | 标签严格配对，一个 `<p>` 只装一段 |
| `\n` + `white-space:pre-wrap`、`<br>` 代码块 | 吞掉换行 | 代码糊成一行 | 逐行 `<p>` + `&nbsp;` 缩进（见 §2.3） |
| 相邻文字/图片 | 自动包 `<span leaf="">` | 一般无害，但会破坏直接子元素选择器 | 结构性容器一律用 `<section>`，别依赖 `img` 是 direct child |
| 嵌套 `<section>` 及其内联 `style` | **原样保留** | — | 横滑、代码块的可靠外壳 |

> 📌 教训：本地 HTML 中 `<img>` 是 flex 容器的直接子元素，浏览器里 `scrollWidth > clientWidth` 一切正常；推到草稿箱后微信插入 `<span leaf="">`，手机端变成多图竖排。**只在本地验证等于没验证。**

## 2. 组件标准写法（可直接复制）

色值仅为示例，请按自己的视觉规范替换；结构性写法不可改。

### 2.1 多图横滑

```html
<section style="display:flex;flex-wrap:nowrap;width:100%;box-sizing:border-box;overflow-x:scroll;overflow-y:hidden;-webkit-overflow-scrolling:touch;margin:16px 0 8px;">
  <section style="flex:0 0 94%;width:94%;margin-right:2%;"><img src="IMAGE_URL_1" style="width:100%;height:auto;display:block;"></section>
  <section style="flex:0 0 94%;width:94%;margin-right:2%;"><img src="IMAGE_URL_2" style="width:100%;height:auto;display:block;"></section>
</section>
<p style="font-size:12px;color:#6b6b6b;line-height:1.5;text-align:center;margin:0 0 24px;">◀ 左右滑动查看更多 ▶</p>
```

- 🔴 **关键**：每张图必须单独包一层带 `flex:0 0 94%` 的 `<section>`；不能把 `flex:0 0 94%` 直接写在 `<img>` 上，微信会用 `<span leaf="">` 把它们合并。
- N 帧 × 96% 宽度使 `scrollWidth` 明显大于 `clientWidth`，手机可真实左右拖动。
- 提示语只留一行，不写「SVG 母版」「点击箭头」「左右按箭头切帧」等元说明。

### 2.2 引用角标与文末来源

```html
正文句尾<span style="font-size:11px;color:#8a94a6;vertical-align:super;">[1,2]</span>。
```

| 位置 | 格式 | 说明 |
|---|---|---|
| 正文 / 表格单元格句尾 | 11px `#8a94a6` `<span>` + `vertical-align:super` | 🔴 不用 `<sup>`；**连排编号合并成逗号**，如 `[1][3][4]` → `[1,3,4]`；紧贴文字、不留前置空格，标点放在引用之后 |
| 上标后紧跟冒号 | 把引用前移到主干 | 例：`剩下都是组合词[1,3,4]：` → `四个坐标拆开[1,3,4]，剩下都是组合词：` |
| 表格「依据」独立列 | 12px `#8a94a6` 普通 `[1,2]` | 单独成格时不作上标，避免孤零零飘高 |
| 文末来源列表 | 每条一个 `<p>`，13px／行距 1.8／`#6b6b6b`，普通 `[1] ...` | 微信过滤外链与锚点，只能「上标编号＋分行来源」静态对照；正文引用正则要**在「来源」标题处切分**，别把文末 `[n]` 误套上标 |

### 2.3 代码块

```html
<section style="background-color:#F7F6F2;border:1px solid #e5e8ef;padding:14px 16px;margin:0 0 24px;">
  <p style="font-family:Consolas,Monaco,monospace;font-size:13px;line-height:1.7;color:#333333;margin:0;text-align:left;word-break:break-all;">&nbsp;&nbsp;SELECT * FROM demo_order;</p>
</section>
```

- 每行一个 `<p>`，缩进空格全部转 `&nbsp;`；不用 `<pre>`、`\n`、`white-space:pre-wrap`、`<br>`。

### 2.4 问题链 / 并列清单

- 并列条目**一条一个 `<p>`**：`margin:0 0 8px`，末条 `margin:0 0 24px`；不把多条挤在同一段靠空格分隔。

### 2.5 口径 / 前提说明段

- 放在第一节末或新节开头，用「先统一口径：……」承接上文，别孤立甩一句「下面全部以……为前提」。
- 只承诺已核实的范围：**「凡写『实测』的……都在本机 X 版本独立测试库复现；未实测的边界只引官方文档、不作实测结论」**，不写「所有现象都已实测」。
- 相邻段落要自洽：标题说「五块前置」时，条目编号与「前四个 / 后两个」之类的概括必须逐条核对。

## 3. 交付前双校验清单

**A. 机器回读（草稿 `draft/get` 或本地静态体检）**
- [ ] 0 个 `<sup>`、0 个 `<style>/<svg>/<script>`、0 处残留 base64（上传前）
- [ ] 引用 `<span>` 数量与正文编号逐条一致（不增不减），文末 `[n]` 未被误套上标
- [ ] 横滑容器有 N 个 `<section style="flex:0 0 94%;width:94%;margin-right:2%;">`，没有 `<span leaf=""><img` 包裹多图的情况
- [ ] 代码块逐行 `<p>` + `&nbsp;`，无 `pre-wrap`
- [ ] HTML 标签配对 0 错；标题、摘要、封面一致

**B. 手机预览（人工确认，不可省）**
- [ ] 横滑图能真实左右拖动，不是纵向拼接
- [ ] 引用呈小号灰色上标、连排合并；文末来源逐条换行可读
- [ ] 代码块缩进与换行正常、不糊成一行；并列清单逐条分行
- [ ] 无说明性废词（「回答 Q」「SVG 母版」「自己跑一遍」「点击可放大」等）
- [ ] 口径段与相邻标题/表格自洽，无过度承诺

> 正则避坑：从 `<sup style="font-size:11px;...">[n]</sup>` 提取编号时必须限定 `\[(\d+)\]`，否则会把 CSS 数字混进引用；文末来源列表要按「来源」标题切分保护。
