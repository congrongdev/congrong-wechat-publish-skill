# 纯内联组件片段库

所有片段均为微信可保留的纯内联写法，色值为通用示例，请按自身视觉规范替换。

## 1. 多图横滑

关键：**每张图各包一层 `<section style="flex:0 0 94%;...">`**，不能把 `flex` 写在 `<img>` 上。

```html
<section style="display:flex;flex-wrap:nowrap;width:100%;box-sizing:border-box;overflow-x:scroll;overflow-y:hidden;-webkit-overflow-scrolling:touch;margin:16px 0 8px;">
  <section style="flex:0 0 94%;width:94%;margin-right:2%;"><img src="IMAGE_URL_1" style="width:100%;height:auto;display:block;"></section>
  <section style="flex:0 0 94%;width:94%;margin-right:2%;"><img src="IMAGE_URL_2" style="width:100%;height:auto;display:block;"></section>
  <section style="flex:0 0 94%;width:94%;margin-right:2%;"><img src="IMAGE_URL_3" style="width:100%;height:auto;display:block;"></section>
</section>
<p style="font-size:12px;color:#6b6b6b;line-height:1.5;text-align:center;margin:0 0 24px;">◀ 左右滑动查看更多 ▶</p>
```

## 2. 正文引用角标（不用 `<sup>`）

```html
正文句尾<span style="font-size:11px;color:#8a94a6;vertical-align:super;">[1,2]</span>。
```

连排 `[1][3][4]` 合并为 `[1,3,4]`；紧贴文字、不留前置空格，标点放在引用之后；上标后紧跟冒号时把引用前移到主干。

## 3. 表格「依据」独立列（12px 灰字，不作上标）

```html
<td style="padding:8px;border:1px solid #e5e8ef;"><span style="font-size:12px;color:#8a94a6;">[1,2]</span></td>
```

## 4. 文末来源逐条分行

```html
<p style="font-size:15px;line-height:1.7;color:#333333;margin:24px 0 12px;"><strong style="font-weight:700;">来源</strong></p>
<p style="font-size:13px;line-height:1.8;color:#6b6b6b;margin:0 0 4px;">[1] 官方文档章节与条款 · 版本号</p>
<p style="font-size:13px;line-height:1.8;color:#6b6b6b;margin:0 0 4px;">[2] 官方文档章节与条款 · 版本号</p>
```

## 5. 代码块（逐行 `<p>` + `&nbsp;`）

```html
<section style="background-color:#F7F6F2;border:1px solid #e5e8ef;padding:14px 16px;margin:0 0 24px;">
  <p style="font-family:Consolas,Monaco,monospace;font-size:13px;line-height:1.7;color:#333333;margin:0;text-align:left;word-break:break-all;">&nbsp;&nbsp;SELECT * FROM demo_order;</p>
  <p style="font-family:Consolas,Monaco,monospace;font-size:13px;line-height:1.7;color:#333333;margin:0;text-align:left;word-break:break-all;">&nbsp;&nbsp;WHERE status = 'NEW';</p>
</section>
```

## 6. 并列清单 / 问题链（逐条独立 `<p>`）

```html
<p style="font-size:16px;line-height:1.7;color:#333333;margin:0 0 8px;"><strong style="color:#4e5969;font-weight:700;">Q1</strong> 第一条问题</p>
<p style="font-size:16px;line-height:1.7;color:#333333;margin:0 0 8px;"><strong style="color:#4e5969;font-weight:700;">Q2</strong> 第二条问题</p>
<p style="font-size:16px;line-height:1.7;color:#333333;margin:0 0 24px;"><strong style="color:#4e5969;font-weight:700;">Q3</strong> 第三条问题</p>
```

## 7. 口径段（承上启下、收紧承诺）

```html
<p style="font-size:16px;line-height:1.7;color:#333333;margin:0 0 24px;">先统一口径：下文以 X 版本默认配置为前提，逐条给出官方文档依据；凡写「实测」的现象都在本机独立测试库复现，未实测的边界只引官方文档、不作实测结论。</p>
```

## 8. 本地预览壳（必须铺浅色底）

正文按微信白底配色（`#333333` 深灰字、`#0c447c` 深蓝标题）。IDE 深色主题下若预览壳不设背景，正文会整片发灰看不清。**只给外层 `#paper` 容器铺底，不写进子元素**，复制按钮用 `selectNodeContents(paper)` 只取内部节点，底色不会带入微信正文。

```html
<div id="paper" style="font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background-color:#fdfcf8;padding:16px;">
  <!-- 正文全部为纯内联样式的 <p>/<h2>/<section> -->
</div>
```
