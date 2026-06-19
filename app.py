"""个人记账本 — Streamlit UI 主程序"""

import streamlit as st
import pandas as pd
import altair as alt
from datetime import date, datetime

from config import CATEGORIES, PAGE_TITLE
from database import init_db, add_transaction, get_transactions, delete_transaction, get_stats


# ==================== 页面设置 ====================
st.set_page_config(page_title=PAGE_TITLE, page_icon="💰", layout="wide")
st.title(PAGE_TITLE)

# 首次运行时初始化数据库
init_db()


# ==================== 侧边栏：添加账目 ====================
st.sidebar.header("📝 添加账目")

with st.sidebar.form("add_form", clear_on_submit=True):
    trans_type = st.radio("收支类型", ["expense", "income"],
                          format_func=lambda x: "💰 收入" if x == "income" else "💸 支出",
                          horizontal=True)
    amount = st.number_input("金额", min_value=0.01, step=0.01, format="%.2f")
    category = st.selectbox("分类", CATEGORIES)
    trans_date = st.date_input("日期", value=date.today())
    note = st.text_input("备注（可选）", max_chars=100, placeholder="例如：午饭、打车...")

    submitted = st.form_submit_button("✅ 添加", use_container_width=True)

    if submitted:
        if amount <= 0:
            st.error("金额必须大于 0")
        else:
            try:
                new_id = add_transaction(
                    amount=amount,
                    trans_type=trans_type,
                    category=category,
                    date=trans_date.strftime("%Y-%m-%d"),
                    note=note
                )
                st.success(f"添加成功！记录 ID: {new_id}")
                st.rerun()
            except Exception as e:
                st.error(f"添加失败：{e}")


# ==================== 主区域 ====================
tab1, tab2 = st.tabs(["📋 账目列表", "📊 分类统计"])


# ==================== Tab 1：账目列表 ====================
with tab1:
    st.subheader("账目列表")

    # 获取所有数据用于提取月份列表
    all_transactions = get_transactions()
    if all_transactions:
        available_months = sorted(
            set(row["date"][:7] for row in all_transactions),
            reverse=True
        )
    else:
        available_months = []

    # 筛选控件
    col1, col2 = st.columns(2)
    with col1:
        month_options = ["全部"] + available_months
        selected_month_display = st.selectbox("按月份筛选", month_options)
    with col2:
        selected_categories = st.multiselect(
            "按分类筛选",
            CATEGORIES,
            default=CATEGORIES
        )

    # 执行查询
    month_filter = None if selected_month_display == "全部" else selected_month_display
    cat_filter = selected_categories if selected_categories else None
    transactions = get_transactions(month=month_filter, categories=cat_filter)

    # 展示表格
    if transactions:
        df = pd.DataFrame(transactions)
        # 格式化展示
        df_display = df[["id", "date", "type", "category", "amount", "note"]].copy()
        df_display["type"] = df_display["type"].replace({"expense": "💸 支出", "income": "💰 收入"})
        df_display["amount"] = df_display["amount"].apply(lambda x: f"¥{x:,.2f}")
        df_display.columns = ["ID", "日期", "类型", "分类", "金额", "备注"]

        st.dataframe(df_display, use_container_width=True, hide_index=True)
        st.caption(f"共 {len(transactions)} 条记录")
    else:
        st.info("暂无账目记录，在侧边栏添加第一条吧！")

    # 删除功能
    st.divider()
    st.subheader("🗑️ 删除账目")

    # 使用 session_state 做二次确认
    if "confirm_delete_id" not in st.session_state:
        st.session_state.confirm_delete_id = None

    del_col1, del_col2 = st.columns([2, 1])
    with del_col1:
        delete_id = st.number_input("输入要删除的记录 ID", min_value=1, step=1, value=1)
    with del_col2:
        if st.session_state.confirm_delete_id != delete_id:
            if st.button("🗑️ 删除", use_container_width=True, type="secondary"):
                st.session_state.confirm_delete_id = delete_id
                st.rerun()
        else:
            st.warning(f"确认删除 ID={delete_id}？此操作不可撤销！")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ 确认删除", use_container_width=True, type="primary"):
                    try:
                        ok = delete_transaction(delete_id)
                        if ok:
                            st.success(f"ID={delete_id} 已删除")
                        else:
                            st.error(f"ID={delete_id} 不存在")
                        st.session_state.confirm_delete_id = None
                        st.rerun()
                    except Exception as e:
                        st.error(f"删除失败：{e}")
            with c2:
                if st.button("❌ 取消", use_container_width=True):
                    st.session_state.confirm_delete_id = None
                    st.rerun()


# ==================== Tab 2：分类统计 ====================
with tab2:
    st.subheader("分类统计")

    # 日期范围选择
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("起始日期", value=date.today().replace(day=1))
    with col2:
        end_date = st.date_input("截止日期", value=date.today())

    if start_date > end_date:
        st.error("起始日期不能晚于截止日期")
    else:
        stats = get_stats(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )

        if stats:
            df_stats = pd.DataFrame(stats)

            # 确保所有分类都在数据中（即使金额为 0）
            for cat in CATEGORIES:
                if cat not in df_stats["category"].values:
                    df_stats = pd.concat([
                        df_stats,
                        pd.DataFrame([{"category": cat, "total_expense": 0, "total_income": 0, "count": 0}])
                    ], ignore_index=True)

            # 按预设分类顺序排列
            df_stats["category"] = pd.Categorical(df_stats["category"], categories=CATEGORIES, ordered=True)
            df_stats = df_stats.sort_values("category")

            # 画柱状图 — 使用 Altair 双柱（支出 + 收入）
            chart_data = df_stats.melt(
                id_vars=["category"],
                value_vars=["total_expense", "total_income"],
                var_name="type",
                value_name="amount"
            )
            chart_data["type"] = chart_data["type"].replace({
                "total_expense": "支出",
                "total_income": "收入"
            })

            chart = (
                alt.Chart(chart_data)
                .mark_bar()
                .encode(
                    x=alt.X("category:N", title="分类", sort=CATEGORIES),
                    y=alt.Y("amount:Q", title="金额 (¥)"),
                    color=alt.Color("type:N", title="类型",
                                    scale=alt.Scale(domain=["支出", "收入"], range=["#e74c3c", "#2ecc71"])),
                    xOffset="type:N",
                    tooltip=[
                        alt.Tooltip("category:N", title="分类"),
                        alt.Tooltip("type:N", title="类型"),
                        alt.Tooltip("amount:Q", title="金额", format=",.2f")
                    ]
                )
                .properties(height=400)
            )
            st.altair_chart(chart, use_container_width=True)

            # 统计表
            st.divider()
            st.subheader("统计明细")

            total_expense = df_stats["total_expense"].sum()
            total_income = df_stats["total_income"].sum()

            df_table = df_stats.copy()
            df_table["占比(支出)"] = df_table["total_expense"].apply(
                lambda x: f"{x / total_expense * 100:.1f}%" if total_expense > 0 else "0%"
            )
            df_table["total_expense"] = df_table["total_expense"].apply(lambda x: f"¥{x:,.2f}")
            df_table["total_income"] = df_table["total_income"].apply(lambda x: f"¥{x:,.2f}")
            df_table.columns = ["分类", "支出合计", "收入合计", "笔数", "支出占比"]
            df_table = df_table[["分类", "支出合计", "收入合计", "笔数", "支出占比"]]

            st.dataframe(df_table, use_container_width=True, hide_index=True)

            # 汇总行
            st.caption(
                f"统计区间：{start_date} ~ {end_date}　|　"
                f"总支出：¥{total_expense:,.2f}　|　"
                f"总收入：¥{total_income:,.2f}　|　"
                f"结余：¥{total_income - total_expense:,.2f}"
            )
        else:
            st.info("该时间范围内暂无数据")
