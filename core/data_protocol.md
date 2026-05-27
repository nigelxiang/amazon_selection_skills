# Data Protocol - 数据源协议

## 去重规则

当卖家精灵和Sorftime返回同一ASIN/关键词/类目数据时：

```
【ASIN级去重】
- 同一ASIN只保留一条记录
- 优先使用卖家精灵数据；若无，使用Sorftime数据
- 标注数据来源

【关键词去重】
- 同一关键词只保留一条
- 搜索量取两个来源的较大值（更保守估计）
- 标注"综合数据"

【市场数据去重】
- 同一类目节点只保留一条
- 优先卖家精灵，Sorftime作为补充字段

【冲突处理】
- 数值差异 < 20%：取平均值，标注"综合"
- 数值差异 > 20%：保留两个值，标注"数据差异较大，建议以卖家精灵为准"
```

去重在 `agents/data_collector.md` 返回数据前执行。

---

## 三层优先级

```
Layer 1: Session缓存（已有数据直接复用）
Layer 2: 卖家精灵（数据质量优先）
Layer 3: Sorftime（补充+独有数据）
```

## 核心原则

1. **缓存优先**：对话中已有该数据 → 直接复用，不重复调用
2. **卖家精灵优先**：有对应工具 → 先用卖家精灵
3. **Sorftime补充**：卖家精灵无此功能/失败/返回空 → Sorftime补充，标注`[sorftime数据]`
4. **不重复采集**：同一数据维度只从一个源获取

## 工具映射表

> 卖家精灵工具前缀：`mcp________`（8个下划线）
> Sorftime工具前缀：`mcp__sorftime__`

| 数据维度 | 卖家精灵（优先）| Sorftime（备用）| 备注 |
|---------|---------------|----------------|------|
| ASIN详情+月销量 | `mcp________asin_detail` | `mcp__sorftime__product_detail` + `mcp__sorftime__product_report` | 二选一 |
| ASIN历史趋势+Keepa | `mcp________keepa_info` | `mcp__sorftime__product_trend` | 二选一 |
| ASIN销量预测 | `mcp________asin_prediction` | `mcp__sorftime__product_trend` | 二选一 |
| ASIN流量词 | `mcp________traffic_keyword` | `mcp__sorftime__product_traffic_terms` | 二选一 |
| ASIN流量词统计 | `mcp________traffic_keyword_stat` | - | 卖家精灵独有 |
| ASIN流量来源 | `mcp________traffic_source` | - | 卖家精灵独有 |
| ASIN关联Listing | `mcp________traffic_listing` | - | 卖家精灵独有 |
| ASIN出单词反查 | `mcp________keyword_order` | - | 卖家精灵独有 |
| ASIN评论 | `mcp________review` | `mcp__sorftime__product_reviews` | 二选一 |
| ASIN优惠趋势 | `mcp________asin_coupon_trend` | - | 卖家精灵独有 |
| 关键词搜索量/竞争 | `mcp________keyword_miner` | `mcp__sorftime__keyword_detail` | 二选一 |
| 关键词市场分析 | `mcp________keyword_research` | `mcp__sorftime__keyword_detail` | 二选一 |
| 关键词扩展 | `mcp________traffic_extend` | `mcp__sorftime__keyword_extends` | 二选一 |
| ABA月度数据 | `mcp________aba_research_monthly` | - | 卖家精灵独有 |
| ABA周度数据 | `mcp________aba_research_weekly` | - | 卖家精灵独有 |
| 类目节点查询 | `mcp________product_node` | `mcp__sorftime__category_name_search` | 二选一 |
| 类目市场统计 | `mcp________market_research_statistics` | `mcp__sorftime__category_report` | 二选一 |
| 类目市场筛选 | `mcp________market_research` | `mcp__sorftime__category_search_from_product_name` | 二选一 |
| 类目商品集中度 | `mcp________market_product_concentration` | - | 卖家精灵独有 |
| 类目品牌集中度 | `mcp________market_brand_concentration` | - | 卖家精灵独有 |
| 类目卖家集中度 | `mcp________market_seller_concentration` | - | 卖家精灵独有 |
| 类目卖家国家分布 | `mcp________market_seller_country_distribution` | - | 卖家精灵独有 |
| 类目卖家类型分布 | `mcp________market_seller_type_concentration` | - | 卖家精灵独有 |
| 类目价格分布 | `mcp________market_price_distribution` | - | 卖家精灵独有 |
| 类目评分分布 | `mcp________market_rating_distribution` | - | 卖家精灵独有 |
| 类目评论数分布 | `mcp________market_ratings_count_distribution` | - | 卖家精灵独有 |
| 类目上架时间分布 | `mcp________market_listing_date_distribution` | - | 卖家精灵独有 |
| 类目上架趋势 | `mcp________market_listing_trend_distribution` | - | 卖家精灵独有 |
| 类目需求趋势 | `mcp________market_product_demand_trend` | `mcp__sorftime__category_trend` | 二选一 |
| 类目A+视频分布 | `mcp________market_ebc_distribution` | - | 卖家精灵独有 |
| 竞品列表 | `mcp________competitor_lookup` | `mcp__sorftime__product_search` | 二选一 |
| BSR销量预测 | `mcp________bsr_prediction` | - | 卖家精灵独有 |
| Google趋势 | `mcp________google_trend` | - | 卖家精灵独有 |
| 1688采购价 | - | `mcp__sorftime__ali1688_similar_product` | Sorftime独有 |
| 类目趋势历史 | - | `mcp__sorftime__category_trend` | Sorftime独有 |
| TikTok热度 | - | `mcp__sorftime__tiktok_similar_product` | Sorftime独有 |
| 潜力产品发现 | - | `mcp__sorftime__potential_product` | Sorftime独有 |
| 竞品关键词排名 | - | `mcp__sorftime__competitor_product_keywords` | Sorftime独有 |

## 调用格式

**卖家精灵**：`mcp________工具名`（前缀8个下划线）
**Sorftime**：`mcp__sorftime__工具名`

## 降级策略

```
卖家精灵失败 → 自动切换Sorftime → 标注[sorftime数据]
Sorftime失败 → 标注"数据暂不可用" → 继续流程
```
