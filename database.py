"""数据库操作层 — 初始化、增删查统计"""

import sqlite3
import os
from config import DB_PATH, CATEGORIES


def get_connection():
    """获取数据库连接（启用 row_factory 返回字典）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """初始化数据库：建表（如不存在则创建）"""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


def add_transaction(amount: float, trans_type: str, category: str, date: str, note: str) -> int:
    """添加一条账目，返回新记录的 ID"""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO transactions (amount, type, category, date, note) VALUES (?, ?, ?, ?, ?)",
        (amount, trans_type, category, date, note)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_transactions(month: str | None = None, categories: list[str] | None = None) -> list[dict]:
    """
    查询账目列表
    - month: YYYY-MM 格式，按月份筛选；传 None 则不过滤月份
    - categories: 分类列表筛选；传 None 或空列表则不过滤分类
    返回按日期降序排列
    """
    conn = get_connection()
    sql = "SELECT * FROM transactions WHERE 1=1"
    params = []

    if month:
        sql += " AND strftime('%Y-%m', date) = ?"
        params.append(month)

    if categories:
        placeholders = ",".join("?" * len(categories))
        sql += f" AND category IN ({placeholders})"
        params.extend(categories)

    sql += " ORDER BY date DESC, id DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_transaction(trans_id: int) -> bool:
    """按 ID 删除账目，返回是否删除成功"""
    conn = get_connection()
    cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (trans_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def get_stats(start_date: str, end_date: str) -> list[dict]:
    """
    按分类汇总统计（指定日期范围内）
    - start_date: 起始日期 YYYY-MM-DD
    - end_date: 截止日期 YYYY-MM-DD
    返回每个分类的：总金额、笔数
    """
    conn = get_connection()
    rows = conn.execute("""
        SELECT
            category,
            SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) AS total_expense,
            SUM(CASE WHEN type='income' THEN amount ELSE 0 END) AS total_income,
            COUNT(*) AS count
        FROM transactions
        WHERE date BETWEEN ? AND ?
        GROUP BY category
        ORDER BY total_expense DESC
    """, (start_date, end_date)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
