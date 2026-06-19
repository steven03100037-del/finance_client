# 💰 个人记账本

基于 Python + Streamlit + SQLite3 的个人记账 Web 工具，无需前端基础即可使用。

## 功能

- **📝 添加账目** — 在网页侧边栏填写金额、分类、日期、备注，支持收入/支出切换
- **📋 账目列表** — 按月份和分类筛选，表格展示所有记录
- **🗑️ 删除账目** — 输入 ID 即可删除，带二次确认防误删
- **📊 分类统计** — 柱状图 + 明细表，展示各分类的支出/收入汇总及占比

## 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.10+ | 编程语言 |
| Streamlit | Web UI 框架（纯 Python，无需 HTML/CSS/JS） |
| SQLite3 | 本地数据库（Python 内置，零配置） |
| Pandas | 数据处理和表格展示 |
| Altair | 交互式柱状图 |

## 项目结构

```
finance_client/
├── README.md      # 本文件
├── CLAUDE.md      # 项目技术文档（给 AI 助手用）
├── config.py      # 常量配置（分类、路径）
├── database.py    # 数据库操作层
├── app.py         # Streamlit UI 主程序
└── finance.db     # SQLite 数据库（自动生成，已 gitignore）
```

## 快速开始

```bash
# 1. 安装依赖
pip install streamlit pandas altair

# 2. 启动应用
streamlit run app.py

# 3. 浏览器访问
# http://localhost:8501
```

## 预设分类

餐饮 · 交通 · 购物 · 娱乐 · 居住 · 其他

## 数据存储

所有数据保存在 `finance.db` 文件中。删除此文件即可清空所有数据，重新启动应用会自动创建。
