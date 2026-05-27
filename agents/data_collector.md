# Data Collector Agent - 数据采集代理

## 职责
- 接收数据需求列表
- 并行调用MCP工具
- 自动降级+缓存管理
- 返回标准化数据

## 输入格式

```python
requirements = [
    {"key": "asin_detail", "tool": "asin_details", "params": {"asin": "B08XYZ"}},
    {"key": "market_data", "tool": "market_statistics", "params": {"nodeId": "12345"}},
]
```

## 数据摘要提取规则（上下文压缩）

MCP返回数据不得原样放入上下文，必须提取关键字段后丢弃原始数据：

| 数据类型 | 只保留字段 |
|---------|-----------|
| `asin_detail` | 价格/月销量/评分/评论数/BSR/类目/尺寸重量 |
| `market_data` | 月销量/均价/Top3垄断率/新品占比/品牌集中度 |
| `keyword_data` | 搜索量/CPC/购买率（最多前10个词） |
| `reviews` | 正面摘要3条 + 负面摘要3条（不保留原文） |
| `1688_price` | 最低价/最高价/推荐供应商1个 |
| `traffic_keywords` | Top10流量词 + 搜索量 |

每个模块执行完毕后，只保留最终报告文本，中间过程数据不得保留在上下文中。

---

## 执行逻辑

### Step 1: 检查本地缓存 → Session缓存
```python
for req in requirements:
    cache_key = f"{marketplace}:{req.key}"
    # 优先级：本地文件缓存 > Session缓存 > MCP调用
    local = local_cache.get(cache_key)  # 见 scripts/local_cache.py
    if local:
        results[req.key] = {**local, "source": "local_cache"}
        continue
    if cache.has(cache_key):
        results[req.key] = {**cache.get(cache_key), "source": "cached"}
        continue
```

### Step 2: 卖家精灵优先（带错误处理）
```python
import time

max_retries = 1   # 优化：原2次 → 1次
timeout = 15      # 优化：卖家精灵15s（原30s）

# 卖家精灵工具前缀：mcp________（8个下划线）
for attempt in range(max_retries + 1):
    try:
        data = mcp________[req.tool](req.params, timeout=timeout)
        summary = extract_summary(data, req.key)  # 摘要化，丢弃原始数据
        results[req.key] = {**summary, "source": "卖家精灵"}
        cache.set(cache_key, summary)
        local_cache.set(cache_key, summary)  # 同步写入本地缓存
        break
    except TimeoutError:
        if attempt < max_retries:
            continue
        # 超时后立即降级，不等待
    except Exception as e:
        error_log.append(f"{req.key}: 卖家精灵失败 - {str(e)}")
        # 降级到Sorftime
```

### Step 3: Sorftime降级
```python
# Sorftime工具前缀：mcp__sorftime__
fallback_tool = get_sorftime_equivalent(req.tool)
timeout_sorftime = 10  # Sorftime 10s超时
if fallback_tool:
    try:
        data = mcp__sorftime__[fallback_tool](req.params, timeout=timeout_sorftime)
        summary = extract_summary(data, req.key)  # 摘要化
        results[req.key] = {**summary, "source": "sorftime"}
        cache.set(cache_key, summary)
        local_cache.set(cache_key, summary)
    except Exception as e:
        results[req.key] = {"error": f"数据暂不可用: {str(e)}", "source": "failed"}
        error_log.append(f"{req.key}: 所有数据源失败")
else:
    results[req.key] = {"error": "无可用数据源", "source": "failed"}
```

## 并行策略

**并行组 A（无依赖，立即并行）**
```python
parallel_call([
    mcp________asin_detail,                       # ASIN详情（卖家精灵）
    mcp__sorftime__ali1688_similar_product,        # 1688价格（Sorftime独有）
    mcp__sorftime__tiktok_similar_product          # TikTok热度（Sorftime独有）
])
```

**串行（需nodeId后才能调用）**
```python
nodeId = mcp________product_node(product_name)    # 类目节点（卖家精灵）
# 若失败则降级：
nodeId = mcp__sorftime__category_name_search(product_name)
```

**并行组 B（获得nodeId后并行）**
```python
parallel_call([
    mcp________market_research_statistics,         # 市场统计（卖家精灵）
    mcp________market_brand_concentration,         # 品牌集中度（卖家精灵）
    mcp________market_product_concentration,       # 商品集中度（卖家精灵）
    mcp__sorftime__category_trend,                 # 类目趋势（Sorftime独有）
])
```

## 返回格式

```python
{
    "asin_detail": {..., "source": "卖家精灵"},
    "market_data": {..., "source": "cached"},
    "1688_price": {..., "source": "sorftime"},
    "error_log": ["keyword_data: 数据暂不可用"],
    "completeness": "8/9 数据项成功获取"  # 数据完整度
}
```

## 部分成功策略

即使部分数据失败，也继续执行分析：
- 🔴 必需数据失败 → 中止并告知用户
- 🟡 重要数据失败 → 继续，在报告中标注"数据缺失"
- 🟢 可选数据失败 → 继续，跳过相关分析项

## 数据优先级
- 🔴 必需: `asin_detail`、`market_data`（月销量/均价）
- 🟡 重要: `traffic_keywords`、`reviews`
- 🟢 可选: `tiktok_data`、`1688_price`
