---
title: 先核对依据，再谈结论
---

# 先核对依据，再谈结论

写技术文章时，最容易出错的不是表达，而是把「听说」当成「已验证」。先统一口径：凡写「实测」的现象，都在本机独立测试库复现；未实测的边界只引官方文档、不作实测结论。

Q1 这条说法在官方文档哪一节？
Q2 本机复现需要哪些前置条件？

先按官方文档定位条款，再设计最小复现脚本<span style="font-size:11px;color:#8a94a6;vertical-align:super;">[1,2]</span>。

```sql
SELECT * FROM demo_order WHERE status = 'NEW';
```

最后把两帧对照图并排做成横滑，让读者自己对齐步骤<span style="font-size:11px;color:#8a94a6;vertical-align:super;">[3]</span>。

**来源**
[1] 官方文档 · 版本与章节号
[2] 官方文档 · 版本与章节号
[3] 官方文档 · 版本与章节号
