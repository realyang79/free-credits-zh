# 贡献指南

欢迎补充新条目、纠正过期信息、实测国内访问情况。

## 收录标准（硬性）

1. **只收官方正规渠道**：官方免费层、学生优惠、OSS 维护者计划。不收假身份、验证代过（SheerID 等）、买号、破解/共享账号等灰产内容，这类 PR/issue 直接关闭。
2. **必须有官方来源**：金额、期限、资格都要能在 `source_url` 指向的官方页面核到。二手博客、论坛帖、AI 生成的汇总不能作为来源。
3. **不猜**：`china_access` 没在中国大陆网络实测过就写 `unknown`；`card_required` 官方没写清就写 `"unknown"`。实测过的请在 `notes_zh` 注明测试环境（如城市/运营商/日期）。
4. 限时活动写明 `expires_at`；无截止日期写 `null`。

## 数据格式

唯一数据源是 [`data/perks.json`](data/perks.json)，每条字段：

| 字段 | 说明 |
|---|---|
| `name` | 名称（唯一） |
| `category` | `ai-coding` / `api` / `cloud` / `domain` / `design` / `devtools` / `other` |
| `audience` | `student` / `oss` / `indie` / `all` |
| `benefit` | 免费额度（中文，照官方页口径） |
| `card_required` | `true` / `false` / `"unknown"` |
| `verification` | 验证方式 / 资格要求 |
| `china_access` | `direct` / `proxy` / `unknown` |
| `expires_at` | `YYYY-MM-DD` 或 `null` |
| `official_url` | 官方领取/定价页（https） |
| `source_url` | 核实来源官方页（https） |
| `last_verified` | 你核对官方页的日期 `YYYY-MM-DD` |
| `notes_zh` | 中文备注：坑、限制、实测环境 |
| `top` | 可选，`true` 表示进 Top 推荐表（维护者决定） |

## 提交流程

```bash
# 1. 改 data/perks.json
# 2. 校验
python3 scripts/validate.py
# 3. 重新生成 README 表格和站点数据（不要手改表格）
python3 scripts/build_readme.py
# 4. 可选：检查链接存活
python3 scripts/check_links.py
```

把 `data/perks.json` 和生成文件（`README.md`、`README.en.md`、`docs/index.html`）一起提交。CI 会跑校验并检查生成文件是否同步。

不想写代码也可以用「新增/纠正一条免费额度」issue 模板提交，维护者会录入。
