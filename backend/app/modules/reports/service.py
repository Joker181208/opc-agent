"""
复盘报告服务：拉取周期数据 -> LLM 生成 Markdown -> 可选 PPTX 导出。
"""
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from app.config import settings
from app.models.ads import AdsData
from app.models.content import ContentHistory
from app.models.reports import ReportHistory
from app.core.llm import chat_completion
from app.utils.logger import get_logger

logger = get_logger(__name__)

# 报告类型映射
REPORT_TYPE_NAMES = {
    "weekly": "周报",
    "monthly": "月报",
    "custom": "自定义报告",
}


class ReportService:
    """复盘报告服务"""

    def __init__(self, db: Session):
        self.db = db

    # ------------------------------------------------------------------
    # 数据收集
    # ------------------------------------------------------------------

    def _collect_data(self, start: date, end: date) -> dict:
        """收集周期内的运营数据（投流 + 内容）"""
        # 投流数据
        ads = self.db.query(AdsData).filter(
            AdsData.data_date >= start,
            AdsData.data_date <= end,
        ).all()

        total_spend = sum(a.spend or 0 for a in ads)
        total_impressions = sum(a.impressions or 0 for a in ads)
        total_clicks = sum(a.clicks or 0 for a in ads)
        total_conversions = sum(a.conversions or 0 for a in ads)

        # 内容数据
        contents = self.db.query(ContentHistory).filter(
            ContentHistory.created_at >= datetime.combine(start, datetime.min.time()),
            ContentHistory.created_at <= datetime.combine(end, datetime.max.time()),
        ).all()

        return {
            "ads_count": len(ads),
            "total_spend": round(float(total_spend), 2),
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_conversions": total_conversions,
            "ctr": round(total_clicks / total_impressions, 4) if total_impressions else 0,
            "content_count": len(contents),
            "content_platforms": list({c.platform for c in contents}),
        }

    # ------------------------------------------------------------------
    # 生成
    # ------------------------------------------------------------------

    async def generate_markdown(
        self, report_type: str, start: date, end: date
    ) -> str:
        """基于周期数据 + LLM 生成 Markdown 报告"""
        data = self._collect_data(start, end)
        type_name = REPORT_TYPE_NAMES.get(report_type, "运营报告")

        prompt = f"""你是新媒体运营复盘专家。请根据以下周期数据，撰写一份专业的 {type_name}。

报告周期: {start} 至 {end}

运营数据:
- 投流记录数: {data['ads_count']} 条
- 总消耗: {data['total_spend']} 元
- 总曝光: {data['total_impressions']}
- 总点击: {data['total_clicks']}
- 总转化: {data['total_conversions']}
- CTR: {data['ctr']}
- 内容创作数: {data['content_count']} 条
- 涉及平台: {', '.join(data['content_platforms']) if data['content_platforms'] else '暂无'}

报告要求（用 Markdown 格式输出）：
1. # 标题：{type_name} - {start} 至 {end}
2. ## 数据概览：用表格呈现关键指标
3. ## 亮点与不足：基于数据分析
4. ## 问题诊断：指出可能的问题
5. ## 下周计划：给出 3-5 条可执行建议

请直接输出 Markdown 内容，不要额外解释。"""

        content = await chat_completion([{"role": "user", "content": prompt}])
        if content:
            return content

        # LLM 失败时用模板兜底
        return self._fallback_markdown(data, report_type, start, end)

    def _fallback_markdown(self, data: dict, report_type: str, start: date, end: date) -> str:
        """LLM 失败时的模板兜底"""
        type_name = REPORT_TYPE_NAMES.get(report_type, "运营报告")
        return f"""# {type_name} - {start} 至 {end}

## 数据概览

| 指标 | 数值 |
|------|------|
| 总消耗 | {data['total_spend']} 元 |
| 总曝光 | {data['total_impressions']} |
| 总点击 | {data['total_clicks']} |
| 总转化 | {data['total_conversions']} |
| CTR | {data['ctr']} |
| 投流记录 | {data['ads_count']} 条 |
| 内容创作 | {data['content_count']} 条 |

## 亮点与不足

- 数据生成中，请稍后手动补充分析。

## 下周计划

- 持续优化内容质量，增加互动引导。
"""

    # ------------------------------------------------------------------
    # PPTX 导出
    # ------------------------------------------------------------------

    async def export_pptx(self, markdown: str, report_type: str, start: date, end: date) -> Optional[str]:
        """
        将 Markdown 报告导出为 PPTX 文件。

        Returns:
            文件相对路径（相对 EXPORT_DIR），失败返回 None
        """
        try:
            from pptx import Presentation
        except ImportError:
            logger.error("python-pptx 未安装")
            return None

        try:
            prs = Presentation()
            # 标题页
            title_slide = prs.slides.add_slide(prs.slide_layouts[0])
            type_name = REPORT_TYPE_NAMES.get(report_type, "运营报告")
            title_slide.shapes.title.text = f"{type_name} {start} 至 {end}"
            if title_slide.placeholders and len(title_slide.placeholders) > 1:
                title_slide.placeholders[1].text = "新媒体运营 OPC 智能体"

            # 内容页：按 Markdown 章节拆分
            sections = self._split_markdown_sections(markdown)
            for title, body in sections:
                slide = prs.slides.add_slide(prs.slide_layouts[1])
                slide.shapes.title.text = title
                # 正文（控制长度）
                text = body[:900]
                if slide.placeholders and len(slide.placeholders) > 1:
                    tf = slide.placeholders[1].text_frame
                    for i, line in enumerate(text.split("\n")[:8]):
                        if i == 0:
                            tf.text = line
                        else:
                            p = tf.add_paragraph()
                            p.text = line

            # 保存
            export_dir = Path(settings.resolve_path(settings.EXPORT_DIR))
            export_dir.mkdir(parents=True, exist_ok=True)
            fname = f"report_{report_type}_{start}_{end}.pptx"
            file_path = export_dir / fname
            prs.save(str(file_path))
            logger.info(f"PPTX 已导出: {file_path}")
            return fname
        except Exception as e:
            logger.error(f"PPTX 导出失败: {e}")
            return None

    @staticmethod
    def _split_markdown_sections(markdown: str) -> list:
        """把 Markdown 按 ## 标题拆成 (标题, 正文) 列表"""
        sections = []
        current_title = "报告内容"
        current_body = []

        for line in markdown.split("\n"):
            if line.startswith("## "):
                if current_body:
                    sections.append((current_title, "\n".join(current_body)))
                current_title = line[3:].strip()
                current_body = []
            elif line.startswith("# "):
                continue  # 主标题跳过
            else:
                current_body.append(line)

        if current_body:
            sections.append((current_title, "\n".join(current_body)))

        # 至少保证一页内容
        if not sections:
            sections = [("报告内容", markdown)]
        return sections

    # ------------------------------------------------------------------
    # 持久化
    # ------------------------------------------------------------------

    def save_record(
        self, report_type: str, start: date, end: date,
        markdown: str, file_path: Optional[str] = None,
    ) -> ReportHistory:
        """保存报告记录"""
        record = ReportHistory(
            report_type=report_type,
            start_date=start,
            end_date=end,
            markdown_content=markdown,
            file_path=file_path,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record
