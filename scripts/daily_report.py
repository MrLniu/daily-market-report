import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

from openai import OpenAI


ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / "reports"
TIMEZONE = ZoneInfo("America/Toronto")


def env(name: str, default: str | None = None, required: bool = False) -> str:
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value or ""


def today_et() -> str:
    return datetime.now(TIMEZONE).strftime("%Y-%m-%d")


def build_prompt(report_date: str) -> str:
    return f"""
请生成一份中文《每日市场洞察、ETF、AI 科技与扫盘分析报告》。

报告日期：{report_date}
目标读者：纯投资新手。
核心理念：长期投资最重要的是风险控制与持续复利，而不是追逐短期暴涨。

硬性规则：
1. 所有数据必须标注来源、数据时间、是否实时/延迟。
2. 禁止编造数据；无法获取的数据必须明确写“未能获取”，不能猜测。
3. 严格区分【客观事实】【市场观点】【AI 推理分析】。
4. 使用通俗中文，专业术语第一次出现时必须解释。
5. 每个主要部分结尾必须有【本部分小结】。
6. 尽量使用邮件可稳定显示的 Markdown 表格、文字条形图、风险温度计、仓位示意图。
7. 不要写“马上买入”，所有观察名单都必须强调不是买入建议。

开头必须包含：
- 今天先看这 5 件事
- 新手读图指南
- 数据真实性说明

报告结构必须完整包括：

第一部分：今日市场核心总结
- 一句话总结市场上涨/下跌核心原因
- 判断 Risk-On、Risk-Off、AI 热潮、泡沫阶段、恐慌阶段或横盘震荡
- 市场状态仪表盘：风险偏好、利率压力、AI热度、估值压力、恐慌程度
- 风险温度计

第二部分：宏观“地心引力”监测
- SPY、QQQ、DIA、IWM：今日涨跌、成交量、趋势判断
- 简单条形图展示指数涨跌
- 美国10年期国债收益率、DXY、美联储降息预期、最新 CPI/PPI
- VIX、CNN Fear & Greed、Put/Call Ratio
- 用白话解释为什么这些会影响股市和 ETF

第三部分：ETF 核心资产分析
- 宽基：VOO、VTI、VFV
- 科技/AI：QQQ、SMH、SOXX、VGT、TEC.TO
- 防御/行业：XLE、XLV、XLF、GLD
- ETF 强弱热力图
- VOO、VTI、QQQ、SMH、SOXX、TEC.TO 持仓重叠分析
- NVIDIA 和 Tesla 实际集中度提醒
- 估值温度：标普500 PE、纳斯达克 PE、半导体估值、AI 板块估值
- ETF 资金流向；无法获取完整 24 小时榜单时必须说明

第四部分：NVIDIA 专项监控
- NVDA 今日涨跌、成交量变化、当前 PE、Forward PE、数据中心业务趋势、AI GPU需求趋势、市场情绪
- 今日涨跌核心原因
- 风险分析：估值、AI泡沫、资本开支依赖、政策风险
- 长期趋势/中期周期/短期情绪
- NVDA 逻辑图：需求端、供给端、估值端、政策端

第五部分：Tesla 专项监控
- TSLA 今日涨跌、电动车需求、中国市场、毛利率、FSD、Robotaxi、储能业务
- 今日核心原因
- Tesla 当前更像汽车公司、AI公司、机器人公司还是高成长科技股
- Tesla 四象限图：汽车、FSD、Robotaxi/机器人、储能

第六部分：AI 产业链监控
- GPU、数据中心、云计算、AI软件、电力需求、半导体设备
- AI 产业链地图
- 判断 AI 是早期成长、高速扩张、过热阶段还是泡沫阶段

第七部分：每日扫盘与候选观察名单
- 3 个以内 ETF 候选
- 3 个以内个股候选
- 每个候选都要解释：这是什么、为什么值得关注、风险在哪里、实际怎么用
- 候选评级表：长期价值、风险等级、新手友好度、当前动作
- 当前动作只能用：可继续观察、适合分批研究、适合长期定投观察、风险偏高，暂不考虑、仅适合小仓位投机
- 必须避免的标的：Meme stock、杠杆ETF、反向ETF、无盈利小盘股、纯新闻炒作股票、流动性太差ETF

第八部分：长期趋势 vs 短期噪音
- 新闻过滤器：长期重要 / 中期观察 / 短期噪音

第九部分：操作建议，仅供参考
- 判断当前市场属于定投区、谨慎区、贪婪区、泡沫区或恐慌区
- 仓位建议：核心宽基ETF、AI/科技ETF、NVIDIA/Tesla 个股、现金、高风险机会仓
- 仓位示意图（文字版）
- 风险提醒
- 今天不该做什么
- 明天重点观察

最后必须列出参考来源链接。
"""


def generate_report(report_date: str) -> str:
    client = OpenAI(api_key=env("OPENAI_API_KEY", required=True))
    model = env("REPORT_MODEL", "gpt-4.1")
    prompt = build_prompt(report_date)

    try:
        response = client.responses.create(
            model=model,
            input=prompt,
            tools=[{"type": "web_search_preview"}],
        )
    except Exception as exc:
        print(f"Web-search report generation failed, retrying without web search: {exc}")
        fallback_prompt = (
            prompt
            + "\n\n注意：本次运行未能启用网页搜索工具，请只使用你能可靠确认的数据；"
            + f"无法获取的实时数据必须写明未能获取。网页搜索错误：{exc}"
        )
        response = client.responses.create(model=model, input=fallback_prompt)

    text = getattr(response, "output_text", None)
    if not text:
        text = str(response)
    return text


def save_report(report_date: str, report: str) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"market_report_{report_date}.md"
    path.write_text(report, encoding="utf-8")
    return path


def send_email(report_date: str, report: str, attachment: Path) -> None:
    gmail_user = env("GMAIL_USER", required=True)
    gmail_app_password = env("GMAIL_APP_PASSWORD", required=True)
    to_email = env("TO_EMAIL", required=True)

    msg = EmailMessage()
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg["Subject"] = f"每日市场洞察、ETF、AI科技与扫盘分析报告 - {report_date}"
    msg.set_content(report)

    msg.add_attachment(
        attachment.read_bytes(),
        maintype="text",
        subtype="markdown",
        filename=attachment.name,
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_user, gmail_app_password)
        smtp.send_message(msg)


def main() -> None:
    if env("ONLY_RUN_DURING_TORONTO_17", "false").lower() == "true":
        now = datetime.now(TIMEZONE)
        if now.hour != 17:
            print(f"Skipping run because Toronto local time is {now:%Y-%m-%d %H:%M}.")
            return

    report_date = env("REPORT_DATE", today_et())
    report = generate_report(report_date)
    path = save_report(report_date, report)
    send_email(report_date, report, path)
    print(f"Saved and emailed report: {path}")


if __name__ == "__main__":
    main()
