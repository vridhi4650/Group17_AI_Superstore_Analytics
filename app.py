
import streamlit as st
import plotly.express as px
from database import get_data
from query_engine import process_question

st.set_page_config(
    page_title="Group 17 Superstore Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI-Powered Superstore Analytics")
st.caption("Group 17 | Interactive Sales & Profit Dashboard")

# Load filter options
regions = get_data(
    "SELECT DISTINCT region FROM orders WHERE region IS NOT NULL"
)["region"].tolist()

categories = get_data(
    "SELECT DISTINCT category FROM orders WHERE category IS NOT NULL"
)["category"].tolist()

st.sidebar.header("Dashboard Filters")

selected_regions = st.sidebar.multiselect(
    "Select Region",
    regions,
    default=regions
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

if not selected_regions or not selected_categories:
    st.warning("Select at least one region and category.")
    st.stop()

region_marks = ",".join(["?"] * len(selected_regions))
category_marks = ",".join(["?"] * len(selected_categories))

where_clause = f"""
WHERE region IN ({region_marks})
AND category IN ({category_marks})
"""

params = selected_regions + selected_categories

# KPIs
kpi_query = f"""
SELECT
    SUM(sales) AS total_sales,
    SUM(profit) AS total_profit,
    SUM(quantity) AS units_sold
FROM orders
{where_clause}
"""

kpi = get_data(kpi_query, params).iloc[0]

c1, c2, c3 = st.columns(3)

c1.metric(
    "Total Sales",
    f"${kpi['total_sales']:,.2f}"
)

c2.metric(
    "Total Profit",
    f"${kpi['total_profit']:,.2f}"
)

c3.metric(
    "Units Sold",
    f"{kpi['units_sold']:,.0f}"
)

st.divider()

# Sales by Category
sales_query = f"""
SELECT category, SUM(sales) AS total_sales
FROM orders
{where_clause}
GROUP BY category
ORDER BY total_sales DESC
"""

sales_data = get_data(sales_query, params)

# Profit by Region
profit_query = f"""
SELECT region, SUM(profit) AS total_profit
FROM orders
{where_clause}
GROUP BY region
ORDER BY total_profit DESC
"""

profit_data = get_data(profit_query, params)

left, right = st.columns(2)

with left:
    st.subheader("Sales by Category")

    fig1 = px.bar(
        sales_data,
        x="category",
        y="total_sales",
        title="Sales Performance by Category"
    )

    st.plotly_chart(fig1, use_container_width=True)

with right:
    st.subheader("Profit by Region")

    fig2 = px.bar(
        profit_data,
        x="region",
        y="total_profit",
        title="Profit Performance by Region"
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

st.subheader("🤖 Ask Questions About Your Data")

st.caption("Ask a business question in natural language.")
st.caption("AI queries use the full dataset, independently of dashboard filters.")

question = st.text_input(
    "Enter your business question",
    placeholder="Example: Which category has the highest sales?"
)

if st.button("Generate Answer", type="primary"):

    if not question.strip():
        st.warning("Please enter a business question.")

    else:
        with st.spinner("Analyzing your question..."):
            response = process_question(question)

            # Display generated SQL
        if response.get("sql"):
            st.subheader("Generated SQL Query")
            st.code(response["sql"], language="sql")

        # Display verification status
        st.subheader("Verification Status")

        if response["status"] == "success":
            st.success("VERIFIED: Answer passed all verification checks.")

            st.subheader("Query Results")
            st.dataframe(
                response["data"],
                use_container_width=True
            )
            
                        # Automatic chart generation
            result_df = response["data"]

            numeric_cols = result_df.select_dtypes(
                include="number"
            ).columns.tolist()

            categorical_cols = result_df.select_dtypes(
                exclude="number"
            ).columns.tolist()

            if len(result_df) == 1 and numeric_cols:

                st.subheader("Key Insights")

                for col in numeric_cols:
                    st.metric(
                        col.replace("_", " ").title(),
                        f"{result_df[col].iloc[0]:,.2f}"
                    )

            elif categorical_cols and numeric_cols and not result_df.empty:

                st.subheader("AI-Generated Visualization")

                fig = px.bar(
                    result_df,
                    x=categorical_cols[0],
                    y=numeric_cols[0],
                    color=categorical_cols[0],
                    title=question
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info(
                    "No suitable chart for this result."
                )

        elif response["status"] == "withheld":
            st.warning("WITHHELD: Answer failed verification.")

            for issue in response.get("issues", []):
                st.write(f"- {issue}")

        elif response["status"] == "rejected":
            st.error("REJECTED: Unsafe or invalid SQL query.")
            st.write(response["message"])

        else:
            st.error(response["message"])   

st.caption("Group 17 | Superstore Analytics Project")