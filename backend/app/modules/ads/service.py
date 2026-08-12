"""
投流分析服务：CSV/Excel 解析入库、聚合统计、LLM 优化建议、投放计划生成。
"""
import io
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List, Dict, Optional

import pandas as pd
from sqlalchemy.orm import Session

from app.models.ads import AdsData
from app.core.llm import chat_completion
from app.utils.logger import get_logger

logger = get_logger(__name__)

# 标准列名映射：CSV/Excel 表头 -> AdsData 字段
# 支持中英文列名
COLUMN_MAP = {
    "date": "data_date",
    "日期": "data_date",
    "时间": "data_date",
    "plan": "plan_name",
    "计划名称": "plan_name",
    "计划": "plan_name",
    "campaign": "plan_name",
    "spend": "spend",
    "消耗": "spend",
    "花费": "spend",
    "cost": "spend",
    "impressions": "impressions",
    "曝光": "impressions",
    "曝光量": "impressions",
    "展示": "impressions",
    "clicks": "clicks",
    "点击": "clicks",
    "点击量": "clicks",
    "conversions": "conversions",
    "转化": "conversions",
    "转化数": "conversions",
    "订单数": "conversions",
    "ctr": "ctr",
    "cpc": "cpc",
    "cpm": "cpm",
    "roi": "roi",
    "roas": "roi",
}

# 必填字段
REQUIRED_FIELDS = ["data_date", "spend"]


class AdsService:
    """投流分析服务"""

    def __init__(self, db: Session):
        self.db = db

    # ------------------------------------------------------------------
    # 解析与入库
    # ------------------------------------------------------------------

    def parse_and_store(
        self, file_bytes: bytes, filename: str, platform: str
    ) -> Dict:
        """
        解析上传的 CSV/Excel 文件并写入 AdsData。

        Args:
            file_bytes: 文件内容
            filename: 文件名（判断格式）
            platform: 平台 (jvguang/doujia)

        Returns:
            {"rows": int, "errors": list[str], "skipped": int}
        """
        ext = Path(filename).suffix.lower()
        errors: List[str] = []
        rows: List[Dict] = []
        skipped = 0

        try:
            if ext == ".csv":
                rows = self._parse_csv(file_bytes)
            elif ext in (".xlsx", ".xls"):
                rows = self._parse_excel(file_bytes)
            else:
                raise ValueError(f"不支持的文件格式: {ext}")
        except Exception as e:
            logger.error(f"解析文件失败 {filename}: {e}")
            raise ValueError(f"解析文件失败: {e}")

        # 清洗并入库
        stored = 0
        for row in rows:
            try:
                record = self._row_to_record(row, platform)
                if record is None:
                    skipped += 1
                    continue
                self.db.add(record)
                stored += 1
            except Exception as e:
                errors.append(f"行数据无效: {e}")
                skipped += 1

        self.db.commit()
        logger.info(f"投流数据入库: {stored} 行，跳过 {skipped}")

        return {"rows": stored, "skipped": skipped, "errors": errors[:20]}

    def _parse_csv(self, data: bytes) -> List[Dict]:
        """解析 CSV，自动检测编码"""
        # 尝试多种编码
        for encoding in ("utf-8-sig", "gbk", "utf-8"):
            try:
                text = data.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ValueError("无法识别文件编码")

        reader = csv.DictReader(io.StringIO(text))
        return [row for row in reader]

    def _parse_excel(self, data: bytes) -> List[Dict]:
        """解析 Excel"""
        df = pd.read_excel(io.BytesIO(data))
        # 转成 dict 列表，处理 NaN
        records = df.to_dict(orient="records")
        result = []
        for rec in records:
            clean = {}
            for k, v in rec.items():
                # pandas NaN 转 None
                if pd.isna(v):
                    clean[k] = None
                else:
                    clean[k] = v
            result.append(clean)
        return result

    def _row_to_record(self, row: Dict, platform: str) -> Optional[AdsData]:
        """单行 -> AdsData，字段映射 + 类型清洗"""
        mapped = {}
        for key, value in row.items():
            if key is None:
                continue
            key_str = str(key).strip().lower()
            field = COLUMN_MAP.get(key_str)
            if field:
                mapped[field] = value

        # 必填校验
        data_date = mapped.get("data_date")
        if data_date is None:
            return None

        # 日期解析
        parsed_date = self._parse_date(data_date)
        if parsed_date is None:
            return None

        # 数值解析
        def _num(v, default=0):
            if v is None:
                return default
            try:
                if isinstance(v, (int, float, Decimal)):
                    return Decimal(str(v))
                s = str(v).replace(",", "").replace("¥", "").replace("￥", "").strip()
                if s in ("", "-", "--"):
                    return default
                return Decimal(s)
            except (InvalidOperation, ValueError):
                return default

        spend = _num(mapped.get("spend"))
        impressions = int(_num(mapped.get("impressions")))
        clicks = int(_num(mapped.get("clicks")))
        conversions = int(_num(mapped.get("conversions")))

        record = AdsData(
            platform=platform,
            data_date=parsed_date,
            plan_name=str(mapped["plan_name"]) if mapped.get("plan_name") else None,
            spend=spend,
            impressions=impressions,
            clicks=clicks,
            conversions=conversions,
            ctr=_num(mapped.get("ctr")) if mapped.get("ctr") is not None else None,
            cpc=_num(mapped.get("cpc")) if mapped.get("cpc") is not None else None,
            cpm=_num(mapped.get("cpm")) if mapped.get("cpm") is not None else None,
            roi=_num(mapped.get("roi")) if mapped.get("roi") is not None else None,
            raw_data=mapped,
        )
        return record

    @staticmethod
    def _parse_date(value) -> Optional[date]:
        """解析各种日期格式"""
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        s = str(value).strip()
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y%m%d"):
            try:
                return datetime.strptime(s, fmt).date()
            except ValueError:
                continue
        return None

    # ------------------------------------------------------------------
    # 聚合分析
    # ------------------------------------------------------------------

    def aggregate(
        self, platform: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Dict:
        """
        聚合投流数据，返回汇总统计。

        Returns:
            {
                "summary": {...}, "by_date": [...], "by_plan": [...],
                "trends": {...}
            }
        """
        query = self.db.query(AdsData)
        if platform:
            query = query.filter(AdsData.platform == platform)
        if start_date:
            query = query.filter(AdsData.data_date >= start_date)
        if end_date:
            query = query.filter(AdsData.data_date <= end_date)

        records = query.all()

        if not records:
            return self._empty_aggregate()

        total_spend = sum(r.spend or 0 for r in records)
        total_impressions = sum(r.impressions or 0 for r in records)
        total_clicks = sum(r.clicks or 0 for r in records)
        total_conversions = sum(r.conversions or 0 for r in records)

        # 按天聚合
        by_date: Dict[str, Dict] = {}
        for r in records:
            key = r.data_date.isoformat()
            d = by_date.setdefault(key, {
                "date": key, "spend": 0, "impressions": 0,
                "clicks": 0, "conversions": 0,
            })
            d["spend"] += r.spend or 0
            d["impressions"] += r.impressions or 0
            d["clicks"] += r.clicks or 0
            d["conversions"] += r.conversions or 0

        # 按计划聚合
        by_plan: Dict[str, Dict] = {}
        for r in records:
            key = r.plan_name or "未命名计划"
            d = by_plan.setdefault(key, {
                "plan": key, "spend": 0, "impressions": 0,
                "clicks": 0, "conversions": 0, "roi_sum": 0, "roi_count": 0,
            })
            d["spend"] += r.spend or 0
            d["impressions"] += r.impressions or 0
            d["clicks"] += r.clicks or 0
            d["conversions"] += r.conversions or 0
            if r.roi is not None:
                d["roi_sum"] += r.roi
                d["roi_count"] += 1

        ctr = total_clicks / total_impressions if total_impressions else 0
        cpc = total_spend / total_clicks if total_clicks else 0
        cpm = total_spend * 1000 / total_impressions if total_impressions else 0
        roi = (total_conversions * 1.0) if total_conversions else 0  # 简化 ROI 口径

        return {
            "summary": {
                "totalSpend": round(float(total_spend), 2),
                "totalImpressions": total_impressions,
                "totalClicks": total_clicks,
                "totalConversions": total_conversions,
                "ctr": round(ctr, 4),
                "cpc": round(float(cpc), 4),
                "cpm": round(float(cpm), 4),
                "days": len(by_date),
                "plans": len(by_plan),
                "records": len(records),
            },
            "byDate": sorted(by_date.values(), key=lambda x: x["date"]),
            "byPlan": sorted(by_plan.values(), key=lambda x: x["spend"], reverse=True),
        }

    def _empty_aggregate(self) -> Dict:
        return {
            "summary": {
                "totalSpend": 0, "totalImpressions": 0, "totalClicks": 0,
                "totalConversions": 0, "ctr": 0, "cpc": 0, "cpm": 0,
                "days": 0, "plans": 0, "records": 0,
            },
            "byDate": [],
            "byPlan": [],
        }

    # ------------------------------------------------------------------
    # LLM 优化建议 / 投放计划
    # ------------------------------------------------------------------

    async def generate_suggestions(
        self, aggregate: Dict, platform: str
    ) -> List[str]:
        """基于聚合数据生成 LLM 优化建议"""
        s = aggregate.get("summary", {})
        top_plans = aggregate.get("byPlan", [])[:3]

        prompt = f"""你是投流数据分析专家。基于以下小红书聚光/抖音抖加投放数据，给出 5 条具体的优化建议。

平台: {platform}
数据摘要:
- 总消耗: {s.get('totalSpend')} 元
- 总曝光: {s.get('totalImpressions')}
- 总点击: {s.get('totalClicks')}
- 总转化: {s.get('totalConversions')}
- CTR: {s.get('ctr')}
- CPC: {s.get('cpc')}
- CPM: {s.get('cpm')}

表现最好的计划:
{chr(10).join(f"- {p['plan']}: 消耗{p['spend']}元, 转化{p['conversions']}个" for p in top_plans) if top_plans else '- 无数据'}

要求：
1. 每条建议简洁具体，可执行
2. 关注预算分配、素材优化、人群定向、出价策略
3. 用中文输出，每条以"- "开头
4. 直接输出建议列表，不要其他解释"""

        content = await chat_completion([{"role": "user", "content": prompt}])
        if not content:
            return ["数据不足，无法生成建议。请先上传投流数据。"]

        # 解析建议行
        suggestions = []
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("-") or line.startswith("•") or line.startswith("*"):
                suggestions.append(line.lstrip("-•* ").strip())
        return suggestions[:5]

    async def generate_plan(self, budget: float, goals: str, platform: str) -> str:
        """生成 LLM 投放计划"""
        prompt = f"""你是投流投放策略专家。请为以下投放需求制定一份可执行的投放计划。

平台: {platform}
预算: {budget} 元
目标: {goals}

请输出：
1. 预算分配建议（按日/按计划）
2. 人群定向建议
3. 素材策略
4. 出价与投放节奏
5. 预期效果与风险

用中文输出，结构清晰。"""

        content = await chat_completion([{"role": "user", "content": prompt}])
        return content or "投放计划生成失败，请稍后重试。"
