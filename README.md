# Daily Market Report

这个仓库用于每天自动生成中文《每日市场洞察、ETF、AI 科技与扫盘分析报告》，并发送到邮箱。

## 功能

- 每个美股交易日加拿大东部时间约 17:30 运行
- 生成 Markdown 报告
- 把报告保存到 `reports/market_report_YYYY-MM-DD.md`
- 通过 Gmail 发送报告正文和附件
- 可以在 GitHub Actions 页面手动运行

## 需要配置的 GitHub Secrets

在仓库页面进入：

`Settings` -> `Secrets and variables` -> `Actions` -> `New repository secret`

添加：

| Secret | 说明 |
|---|---|
| `OPENAI_API_KEY` | OpenAI API Key，用于生成报告 |
| `GMAIL_USER` | 发件 Gmail，例如 `maruiliang666@gmail.com` |
| `GMAIL_APP_PASSWORD` | Gmail 应用专用密码，不是普通登录密码 |
| `TO_EMAIL` | 收件邮箱，例如 `williamrt1654@gmail.com` |

可选变量：

| Variable | 默认值 |
|---|---|
| `REPORT_MODEL` | `gpt-5.2` |

## Gmail 应用专用密码

Gmail 需要开启两步验证后，创建 App Password。  
路径通常是：

`Google Account` -> `Security` -> `2-Step Verification` -> `App passwords`

然后把生成的 16 位应用专用密码填入 `GMAIL_APP_PASSWORD`。

## 时间说明

GitHub Actions 的定时器使用 UTC，没有原生时区支持。当前 workflow 同时设置了夏令时和冬令时两个时间：

```yaml
cron: "30 21 * * 1-5"
cron: "30 22 * * 1-5"
```

脚本会在定时运行时检查多伦多本地时间，只在 17 点这个小时真正生成和发送报告，避免夏令时/冬令时重复发送。

## 手动运行

进入仓库的 `Actions` 页面，选择 `Daily Market Report`，点击 `Run workflow`。

可以填写 `report_date`，例如：

```text
2026-05-13
```
