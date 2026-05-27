"""
分析历史记录 - 记录每次分析的摘要信息
保存路径：桌面/amazon_cache/analysis_history.json
"""
import json
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path.home() / "Desktop" / "amazon_cache" / "analysis_history.json"


def append(record: dict) -> None:
    """追加一条分析记录"""
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    history = _load()
    record["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append(record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def search(product: str = None, marketplace: str = None, limit: int = 10) -> list:
    """按产品名或站点查询历史记录"""
    history = _load()
    results = history
    if product:
        results = [r for r in results if product.lower() in r.get("product", "").lower()]
    if marketplace:
        results = [r for r in results if r.get("marketplace") == marketplace]
    return results[-limit:]


def _load() -> list:
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


# 使用示例（由 full_evaluation.md 在分析完成后调用）:
# history_log.append({
#     "product": "硅胶冰格",
#     "marketplace": "US",
#     "module": "full_evaluation",
#     "score": 72,
#     "verdict": "可以做",
#     "key_metrics": {
#         "monthly_sales": 120000,
#         "avg_price": 29.9,
#         "profit_margin": "28%"
#     }
# })
