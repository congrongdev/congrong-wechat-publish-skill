---
name: congrong-wechat-publish-skill
description: "Convert Markdown articles into WeChat Official Account inline HTML and diagnose mobile layout failures such as broken horizontal sliding, degraded citation superscripts, nested paragraph corruption, and code blocks collapsing into one line. Use when asked to generate a WeChat inline edition, fix WeChat draft layout, check HTML compatibility before pushing to the draft box, or run a pre-publish HTML inspection. Not for cover design, topic planning, or article writing."
description_zh: "把 Markdown 文章排版为微信公众号可粘贴的纯内联 HTML，并排查手机端排版错乱、横滑失效、引用角标退化、代码块糊成一行等问题。当用户要求生成微信内联版、整改公众号草稿排版、检查微信正文 HTML 兼容性、推送草稿箱前自检时使用；不用于封面设计、选题策划或正文写作。"
description_en: "Convert Markdown articles into WeChat Official Account inline HTML and diagnose mobile layout failures, including broken horizontal sliding, degraded citation superscripts, nested paragraph corruption, and collapsed code blocks. Use before pushing to the WeChat draft box."
display_name: "微信正文排版与兼容"
display_name_en: "WeChat Article HTML Publisher"
agent_created: true
version: 0.1.0
author: "congrong-wechat-publish-skill contributors"
category: "writing"
allowed-tools: "Read, Write, Edit, Bash, Glob, Grep"
---

# 微信正文排版与兼容

> 核心结论：**本地浏览器过关 ≠ 微信过关**。微信导入和保存正文时会改写 HTML，所有排版组件必须经「静态体检 + 草稿回读 + 手机预览」验收。

## 何时使用

- 把 Markdown 成稿转成可直接粘贴进公众号后台的纯内联 HTML；
- 排查手机预览中横滑失效、引用 `[1][2]` 变成正文方括号、代码块糊成一行、段落两端拉伸；
- 推送草稿箱前的 HTML 自检，或回读草稿内容后核对微信是否改写了结构。

不适用：封面/配图设计、标题与选题、正文内容写作。

## 工作流决策树

| 用户意图 | 走哪条路 |
|---|---|
| 「把这份 MD 排成微信内联版」 | 完整流程（步骤 1–5） |
| 「手机上横滑没生效／引用格式丑／代码换行没了」 | 先读 `references/wechat-html-compat.md` 定位改写规则，再局部修复并体检 |
| 「推草稿箱前帮我检查」 | 步骤 4 体检＋步骤 5 双校验清单，并读 `references/draft-api-notes.md` |
| 「回读草稿发现排版不对」 | 对照兼容矩阵逐项核对，按清单重新提交局部修改 |

## 完整流程

### 步骤 1 · 确认输入与边界
确认源文件（Markdown 或已有 HTML）、正文是否含引用编号与文末来源、是否含多图横滑或代码块。不改动文章的事实、数据与结论，只处理排版与 HTML 结构。

### 步骤 2 · 加载兼容矩阵
读取 `references/wechat-html-compat.md`，严格按其中的「微信改写清单」和「组件标准写法」生成 HTML。关键红线：
- 全内联 `style`，禁止 `<style>`、`<svg>`、`<script>`、`class`、外链、锚点；
- `<sup>` 会被整标签过滤，引用角标一律用 `<span>`＋`vertical-align:super`；
- 横滑多图每张必须各包一层 `<section style="flex:0 0 94%;...">`，不能把 `flex` 写在 `<img>` 上；
- 代码块逐行 `<p>`＋`&nbsp;` 缩进，不依赖 `\n`、`white-space:pre-wrap` 或 `<br>`。

### 步骤 3 · 套用标准组件
从 `assets/components.md` 复制横滑、引用角标、来源分行、代码块、并列清单、口径段的标准片段，按文章内容填入。正文不写「点击可放大」「SVG 母版」「按箭头切换」等后台不会保留的元说明。

### 步骤 4 · 静态体检（必须 0 错）
运行体检脚本，解除所有 ERROR 后才可交付：

```bash
python scripts/check_html.py <html-file>
python scripts/check_html.py <html-file> --for-upload   # 推送微信 API 前：base64 视为 ERROR
```

脚本用 Python 标准库实现，检查禁用标签、flex 横滑结构、标签配对、嵌套 `<p>`、裸引用编号、来源列表保护、base64 残留等。

### 步骤 5 · 交付双校验清单
向用户同时给出两类验收项，并明确「未做手机预览不算验收完成」：
- **机器回读**：通过公众号草稿 `draft/get` 核对 0 个 `<sup>`、0 个禁用标签、0 处 base64 残留、横滑子项完整、标签配对 0 错；
- **手机预览**：人工确认横滑能真实拖动、引用为小号灰色上标且连排合并、代码块换行缩进正常、来源逐条可读。

推送草稿箱相关的 API 细节、错误码与凭据纪律见 `references/draft-api-notes.md`。**本 Skill 不读取、不保存、不转述任何公众号密钥**；凭据只能由用户自行经环境变量提供给其临时脚本。

## 资源索引

- `references/wechat-html-compat.md`：微信 HTML 改写实测清单、组件标准写法、双校验清单
- `references/draft-api-notes.md`：草稿箱 API 字段、常见错误码与凭据纪律
- `scripts/check_html.py`：本地静态体检脚本（纯标准库）
- `assets/components.md`：可直接复制的纯内联组件片段
- `examples/`：无涉密的输入/输出对照样例
