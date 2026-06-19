# 个人记账本 (Personal Finance Tracker)

基于 Python + Streamlit + SQLite3 的个人记账 Web 工具。

## 技术栈
- **Python 3.10+**
- **Streamlit** — Web UI 框架
- **SQLite3** — 本地数据库（Python 内置）
- **Pandas** — 数据处理和表格展示
- **Altair** — 交互式图表

## 项目结构

```
finance_client/
├── CLAUDE.md      # 本文件，项目文档
├── config.py      # 常量配置（分类、路径）
├── database.py    # 数据库操作层
├── app.py         # Streamlit UI 主程序
└── finance.db     # SQLite 数据库（自动生成，已 gitignore）
```

依赖方向：`config.py` ← `database.py` ← `app.py`

## 各模块职责

### config.py
- `CATEGORIES` — 6 个预设分类：餐饮、交通、购物、娱乐、居住、其他
- `DB_PATH` — 数据库文件路径
- `PAGE_TITLE` — 页面标题

### database.py
- `init_db()` — 初始化数据库，建表
- `add_transaction(amount, type, category, date, note)` — 添加记录
- `get_transactions(month, categories)` — 查询列表（支持筛选）
- `delete_transaction(trans_id)` — 按 ID 删除
- `get_stats(start_date, end_date)` — 分类汇总统计

### app.py
- Streamlit 单页应用
- 侧边栏：添加账目表单
- Tab 1：账目列表 + 筛选 + 删除
- Tab 2：分类统计（柱状图 + 统计表）

## 数据库表结构

`transactions` 表：
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `amount` REAL NOT NULL
- `type` TEXT NOT NULL ('expense' | 'income')
- `category` TEXT NOT NULL
- `date` TEXT NOT NULL (YYYY-MM-DD)
- `note` TEXT DEFAULT ''

## 运行方式

```bash
# 安装依赖
pip install streamlit pandas altair

# 启动应用
streamlit run app.py

# 浏览器访问 http://localhost:8501
```
