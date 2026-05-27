# Cache Manager - 三层缓存管理

## 缓存优先级（从高到低）

```
Layer 1: 本地文件缓存（跨会话持久化，见 scripts/local_cache.py）
Layer 2: Session内存缓存（当前对话复用）
Layer 3: MCP调用（实时获取）
```

调用任何MCP前，必须按此顺序检查：本地缓存 → Session缓存 → MCP。

## 本地文件缓存（跨会话）

缓存目录：`桌面/amazon_cache/`
文件命名：`{marketplace}_{data_type}_{identifier}_{YYYYMM}.json`

| 数据类型 | 有效期 | 理由 |
|---------|--------|------|
| ASIN详情 | 3天 | 价格/销量变化较快 |
| 市场数据 | 7天 | 类目数据相对稳定 |
| 关键词数据 | 7天 | 搜索量月度更新 |
| 1688价格 | 1天 | 价格波动频繁 |
| 类目节点ID | 30天 | 几乎不变 |

读取本地缓存不消耗MCP token，只消耗少量上下文token（摘要后约200 tokens）。

## 缓存键设计（含站点隔离）

```python
# 格式: {marketplace}:{data_type}:{identifier}
cache = {
  "US:asin_detail:B08XYZ": {detail: {...}, trend: {...}, reviews: {...}},
  "US:market:12345": {stats: {...}, top100: [...]},
  "US:keyword:折叠椅": {volume: 50000, cpc: 1.2},
  "CN:1688:折叠椅": [{price: 15, supplier: "..."}]
}
```

## 缓存规则

### 1. 调用前检查（三层顺序）
任何MCP调用前先查缓存：
```python
cache_key = f"{marketplace}:{data_type}:{identifier}"
# 1. 本地文件缓存
local = local_cache.get(cache_key)  # scripts/local_cache.py
if local:
    return {**local, "source": "local_cache"}
# 2. Session缓存
if cache.has(cache_key):
    return {**cache.get(cache_key), "source": "cached"}
# 3. 调用MCP，结果同时写入两层缓存
```

### 2. 跨模块复用
- market_scout获取的市场数据 → profit_lab可直接用
- product_spy获取的ASIN详情 → full_evaluation可直接用

### 3. 标注来源
缓存数据标注 `[cached]` 或 `[来自缓存]`

### 4. 生命周期
- Session缓存：对话结束自动清空
- 本地文件缓存：按数据类型有效期自动过期（见上表）

## 可缓存数据类型

- `asin_detail` - ASIN详情（售价/尺寸/重量/类目/月销量）
- `market_data` - 类目市场数据（月销量/均价/集中度）
- `keyword_data` - 关键词搜索量/CPC
- `1688_price` - 1688采购价
- `traffic_keywords` - ASIN流量词列表
- `nodeId` - 类目节点ID

## 站点隔离说明

同一ASIN在不同站点数据不同，缓存键必须包含站点代码。
例如：`US:asin_detail:B08XYZ` 和 `DE:asin_detail:B08XYZ` 是不同缓存项。
