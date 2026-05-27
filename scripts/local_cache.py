"""
本地文件缓存 - 跨会话持久化
缓存目录：桌面/amazon_cache/
文件命名：{marketplace}_{data_type}_{identifier}_{YYYYMM}.json
"""
import json
import os
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

# 各数据类型有效期（天）
TTL_DAYS = {
    "asin_detail": 3,
    "market_data": 7,
    "keyword_data": 7,
    "1688_price": 1,
    "nodeId": 30,
    "traffic_keywords": 7,
    "category_trend": 7,
    "reviews": 3,
}
DEFAULT_TTL = 3

CACHE_DIR = Path.home() / "Desktop" / "amazon_cache"


def _cache_path(cache_key: str) -> Path:
    """将 marketplace:data_type:identifier 转为文件路径"""
    parts = cache_key.split(":", 2)
    marketplace = parts[0] if len(parts) > 0 else "UNKNOWN"
    data_type = parts[1] if len(parts) > 1 else "misc"
    identifier = parts[2] if len(parts) > 2 else "default"
    # 对identifier做hash避免文件名过长或含非法字符
    id_hash = hashlib.md5(identifier.encode()).hexdigest()[:8]
    month = datetime.now().strftime("%Y%m")
    filename = f"{marketplace}_{data_type}_{id_hash}_{month}.json"
    return CACHE_DIR / marketplace / data_type / filename


def get(cache_key: str) -> dict | None:
    """读取本地缓存，过期返回None"""
    path = _cache_path(cache_key)
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            entry = json.load(f)
        saved_at = datetime.fromisoformat(entry["_saved_at"])
        data_type = cache_key.split(":")[1] if ":" in cache_key else "misc"
        ttl = TTL_DAYS.get(data_type, DEFAULT_TTL)
        if datetime.now() - saved_at > timedelta(days=ttl):
            path.unlink(missing_ok=True)
            return None
        return entry["data"]
    except Exception:
        return None


def set(cache_key: str, data: dict) -> None:
    """写入本地缓存"""
    path = _cache_path(cache_key)
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "_saved_at": datetime.now().isoformat(),
        "_cache_key": cache_key,
        "data": data,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entry, f, ensure_ascii=False, indent=2)


def invalidate(cache_key: str) -> None:
    """手动使某个缓存失效"""
    path = _cache_path(cache_key)
    path.unlink(missing_ok=True)
