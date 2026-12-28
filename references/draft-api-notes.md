# 公众号草稿箱 API 踩坑记录（不含凭据）

> 仅记录接口字段、错误码与操作流程。**本 Skill 不读取、不保存、不转述任何 AppID / AppSecret / access_token / 草稿 JSON**。

## 1. 凭据与启用时机

- 凭据只由使用者自行保管，经环境变量传给临时脚本，用完即删；不写入仓库、对话、日志或交付文件。
- 仅在明确放行「可以推送草稿箱」之后才调用推送接口；写稿、润色、出图、体检与复盘阶段一律不读取凭据。
- 正文图片必须先经 `media/uploadimg` 换取 `mmbiz.qpic.cn` 链接；正文 API 不认 `data:image/...` base64 内嵌。

## 2. 常用接口顺序

1. `GET /cgi-bin/token?grant_type=client_credential&appid=...&secret=...` → `access_token`
2. `POST /cgi-bin/media/uploadimg` → 每张正文图的 `url`
3. `POST /cgi-bin/draft/add` → 草稿 `media_id`
4. `GET /cgi-bin/draft/get`（body `{"media_id": ...}`）→ 回读微信实际保存的正文
5. 整改用 `POST /cgi-bin/draft/update`

## 3. `draft/update` 字段纪律

payload 顶层必须是：

```json
{
  "media_id": "...",
  "index": 0,
  "articles": {
    "title": "...",
    "author": "...",
    "digest": "...",
    "content": "...",
    "thumb_media_id": "...",
    "show_cover_pic": 0,
    "need_open_comment": 0,
    "only_fans_can_comment": 0
  }
}
```

- 🔴 用 `news_item` 代替 `articles` 会报 `40007 invalid media_id`。
- 🔴 **大段整节替换会触发腾讯 WAF `501`**（返回 `waf.tencent.com/501page.html`），并非正文长度超限。改为「删元说明 → 改代码块 → 换图组件 → 改引用」分步局部提交，每步 `draft/get` 回读确认。
- 🔴 **推送正文只取本地预览壳 `<div id="paper">` 内部内容**，不带复制按钮与 `<script>`（否则静态体检报 `forbidden-tag`）。
- 🔴 **封面永久素材用 `POST /cgi-bin/material/add_material?access_token=TOK&type=image`**（multipart 字段名 `media`），返回 `media_id` 才能作为 `thumb_media_id`；正文配图用 `/cgi-bin/media/uploadimg` 只换 URL。`type` 必须拼在 `?access_token=` 之后，写成 `.../add_material&type=image?access_token=...` 会报 `40066 invalid url`。

## 4. 常见错误码

| 错误码 | 含义 | 处理 |
|---|---|---|
| `40164 invalid ip` | 出口 IP 不在白名单 | 查当前出口 IP，在公众号后台「开发 → 开发设置 → IP 白名单」**换行追加对应 `/24` 网段**（多个网段不能用顿号分隔），保留旧条目，约 1 分钟后重试。出口 IP 会跨运营商网段跳，单个 `/24` 不保证长期有效 |
| `40007 invalid media_id` | `media_id` 无效或 payload 字段名错 | 先核对 `articles` 字段与 `draft/get` 返回的 `media_id` |
| `40066 invalid url` | 上传接口 URL 拼错或用了不存在的路径 | 永久封面用 `material/add_material?access_token=TOK&type=image`，参数必须在 `?` 之后 |
| `48001 api unauthorized` | 接口未授权 | 数据统计类 `datacube/*` 接口仅企业主体已认证账号可用，个人主体订阅号调不了，改走后台人工取数 |
| WAF `501` | 大段 HTML 替换触发防护 | 拆成多次局部小改，见 §3 |

## 5. 回读必查五项

`draft/get` 回读后核对：
1. 0 个 `<sup>`、0 个 `<style>/<svg>/<script>`、0 处残留 base64；
2. 引用 `<span>` 数量与正文编号逐条一致，文末来源 `[n]` 未被误套上标；
3. 横滑容器内有 N 个 `<section style="flex:0 0 94%;width:94%;margin-right:2%;">`，没有 `<span leaf=""><img` 包裹多图；
4. 代码块逐行 `<p>` + `&nbsp;`，无 `pre-wrap`；
5. HTML 标签配对 0 错；标题、摘要、封面 `thumb_media_id` 一致。

> 机器回读之后仍必须在手机预览确认，详见 `wechat-html-compat.md` §3。
