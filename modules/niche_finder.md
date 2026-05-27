# Niche Finder - 蓝海发现模块

## 触发词
找蓝海、推荐品类、找机会、新品方向

## 数据需求
```python
requirements = [
    # 卖家精灵：关键词市场分析（优先）
    {"key": "keyword_research",  "tool": "mcp________keyword_research",                "params": {"keywords": keyword, "marketplace": marketplace},       "priority": "required"},
    # 卖家精灵：市场筛选
    {"key": "market_research",   "tool": "mcp________market_research",                 "params": {"marketplace": marketplace, "departmentKeyword": keyword},"priority": "important"},
    # Sorftime：潜力产品（独有）
    {"key": "potential_products","tool": "mcp__sorftime__potential_product",            "params": {"amzSite": marketplace, "searchName": keyword},          "priority": "important"},
    # Sorftime：类目搜索（补充）
    {"key": "category_list",     "tool": "mcp__sorftime__category_search_from_product_name","params": {"searchName": keyword, "amzSite": marketplace},     "priority": "optional"},
]
```

## 执行流程

### Step 1: 输入验证
```python
marketplace = router_result.get("marketplace", "US")

# 如果用户提供了关键词，验证
if user_keyword:
    from core.validator import validate_product_name
    valid, keyword = validate_product_name(user_keyword)
    if not valid:
        keyword = None  # 无关键词时做全类目蓝海搜索
```

### Step 2: 调用data_collector
```python
data = agents/data_collector.collect(requirements, marketplace=marketplace)

if data["potential_products"].get("error"):
    return "❌ 无法获取潜力产品数据，请稍后重试"
```

### Step 3: 筛选条件
- 月销量: 500-5000件（中等规模，竞争不过激）
- 新品占比: >20%（市场仍在成长）
- 竞争度: 中低（Top3垄断率 <40%）
- Amazon自营占比: <20%（避免直接竞争）

### Step 4: 输出
使用 `templates/output_formats.md` 中的 `niche_finder_template`
