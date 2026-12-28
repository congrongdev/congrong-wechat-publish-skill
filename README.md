# congrong-wechat-publish-skill

把 Markdown 文章排成微信公众号可粘贴的纯内联 HTML，并把「手机端排版为什么会乱」变成可检查的规则。

> 核心结论：**本地浏览器过关 ≠ 微信过关**。微信导入与保存正文时会过滤 `<sup>`、把连续 `<img>` 包进同一个 `<span leaf="">`、拆开嵌套 `<p>`、吞掉 `pre-wrap` 换行。本 Skill 的规则来自真实草稿箱导入与手机预览实测。

## 安装（WorkBuddy）

1. 点击 **Code → Download ZIP** 下载仓库源码（或下载 Release 中提供的 `congrong-wechat-publish-skill.zip`）并解压；
2. 把解压出的 `congrong-wechat-publish-skill/` 目录放到：
   - 用户级（所有项目可用）：`C:\Users\<你的用户名>\.workbuddy\skills\congrong-wechat-publish-skill\`（macOS/Linux：`~/.workbuddy/skills/congrong-wechat-publish-skill/`）
   - 项目级（随仓库共享）：`<项目>/.workbuddy/skills/congrong-wechat-publish-skill/`
3. 在 WorkBuddy 里直接用自然语言提需求，无需记命令。

其他兼容 `SKILL.md` 约定的 Agent（如 Claude Code / Codex）可直接把仓库目录作为 Skill 使用；`agent_created: true` 为 WorkBuddy 专属字段，其他端会忽略。

## 怎么用

直接说人话即可：

- 「把 `article.md` 转成公众号微信内联版，我准备推草稿箱」
- 「帮我检查这段公众号 HTML，手机上横滑没生效」
- 「引用为什么变成 `[1][2]` 了？按规范整改」
- 「推草稿箱前帮我做一次排版排查」

Agent 会加载本 Skill，按 `references/wechat-html-compat.md` 套用 `assets/components.md` 的标准组件，并运行 `scripts/check_html.py` 体检。

也可以单独跑静态体检：

```bash
python scripts/check_html.py article_微信内联版.html
python scripts/check_html.py article_微信内联版.html --for-upload   # 推送 API 前，base64 视为 ERROR
```

退出码：`0` = 无 ERROR，`1` = 有 ERROR，`2` = 文件/用法错误。`WARN` 不阻断本地预览，但 `--for-upload` 下 base64 会升为 ERROR。脚本会自动忽略本地预览壳（`id="paper"` 之外的复制按钮与脚本），只检查正文区；若来源列表里用了 `<a href>` 外链，会报 `no-link`——因为微信导入时会剥掉链接，来源应写纯文本。`media/uploadimg` 返回 `http://mmbiz.qpic.cn/...`（http 而非 https）属正常，体检脚本两种协议均认可。正文用 `<code>...</code>` 引用反例字面量（如 `[1][2]`、`white-space:pre-wrap`）时，脚本会忽略其中的文字规则，避免「讲踩坑的文章」被自己的检查器误报。

## 目录结构

```
congrong-wechat-publish-skill/
├── SKILL.md                       # 触发条件、流程、资源索引
├── references/
│   ├── wechat-html-compat.md      # 微信改写实测清单＋组件标准写法＋双校验清单
│   └── draft-api-notes.md         # 草稿箱 API 字段、错误码与凭据纪律（不含密钥）
├── scripts/
│   └── check_html.py              # 纯标准库静态体检脚本
├── assets/
│   └── components.md              # 横滑/上标/来源/代码块/清单标准片段
├── examples/
│   ├── demo.md
│   └── demo_微信内联版.html        # 无涉密输入/输出对照
├── .gitignore
└── LICENSE
```

## 🔴 关于密钥

**本 Skill 不读取、不保存、不转述任何公众号 AppID、AppSecret、access_token 或草稿 JSON。** 推送草稿箱需要使用者自行保管凭据、经环境变量提供给自己的临时脚本，并自行配置公众号后台 IP 白名单。本仓库不含凭据，也不含任何真实运营数据。

## 验收纪律

1. 静态体检 0 ERROR；
2. 推送后用草稿回读接口核对微信是否改写了 HTML；
3. **手机预览人工确认**横滑拖动、灰色上标、代码块换行与来源分行——本地浏览器过关不算过关。

## License

MIT，见 `LICENSE`。欢迎提 Issue 分享新的微信改写实测案例。
