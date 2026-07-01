import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

st.set_page_config(page_title="Marketing Analytics", layout="wide", page_icon="📊")
st.title("📊 Customer Marketing Analytics Dashboard")
st.markdown("---")

@st.cache_data
def load_data():
    conn = sqlite3.connect("marketing.db")
    df = pd.read_sql("SELECT * FROM customers", conn)
    conn.close()
    return df

df = load_data()

st.sidebar.header("🔍 Filters")

country = st.sidebar.multiselect("Country", options=sorted(df["Country"].unique()), default=sorted(df["Country"].unique()))
education = st.sidebar.multiselect("Education", options=sorted(df["Education"].unique()), default=sorted(df["Education"].unique()))
marital = st.sidebar.multiselect("Marital Status", options=sorted(df["Marital_Status"].unique()), default=sorted(df["Marital_Status"].unique()))
income_range = st.sidebar.slider("Income Range", int(df["Income"].min()), int(df["Income"].max()), (int(df["Income"].min()), int(df["Income"].max())))

filtered = df[
    (df["Country"].isin(country)) &
    (df["Education"].isin(education)) &
    (df["Marital_Status"].isin(marital)) &
    (df["Income"].between(income_range[0], income_range[1]))
]

st.subheader("📌 Key Metrics")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Customers", f"{len(filtered):,}")
k2.metric("Avg Income", f"${filtered['Income'].mean():,.0f}")
k3.metric("Avg Total Spend", f"${filtered['Total_Spend'].mean():,.0f}")
k4.metric("Campaign Response Rate", f"{filtered['Response'].mean()*100:.1f}%")

st.markdown("---")

st.subheader("👥 Customer Demographics")
c1, c2 = st.columns(2)

with c1:
    fig = px.histogram(filtered, x="Age", nbins=30, title="Age Distribution", color_discrete_sequence=["steelblue"])
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig = px.histogram(filtered, x="Income", nbins=30, title="Income Distribution", color_discrete_sequence=["darkorange"])
    st.plotly_chart(fig, use_container_width=True)

st.subheader("💰 Spending & Channel Patterns")
c3, c4 = st.columns(2)

with c3:
    spend_cols = ["MntWines","MntFruits","MntMeatProducts","MntFishProducts","MntSweetProducts","MntGoldProds"]
    avg_spend = filtered[spend_cols].mean().reset_index()
    avg_spend.columns = ["Category", "Avg Spend"]
    avg_spend["Category"] = ["Wines","Fruits","Meat","Fish","Sweets","Gold"]
    fig = px.bar(avg_spend, x="Category", y="Avg Spend", title="Avg Spend by Product Category", color="Category")
    st.plotly_chart(fig, use_container_width=True)

with c4:
    channel_cols = ["NumWebPurchases","NumCatalogPurchases","NumStorePurchases","NumDealsPurchases"]
    avg_channels = filtered[channel_cols].mean().reset_index()
    avg_channels.columns = ["Channel", "Avg Purchases"]
    avg_channels["Channel"] = ["Web","Catalog","Store","Deals"]
    fig = px.bar(avg_channels, x="Channel", y="Avg Purchases", title="Avg Purchases by Channel", color="Channel")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("📣 Campaign Performance")
c5, c6 = st.columns(2)

with c5:
    camp_cols = ["AcceptedCmp1","AcceptedCmp2","AcceptedCmp3","AcceptedCmp4","AcceptedCmp5","Response"]
    camp_labels = ["Cmp1","Cmp2","Cmp3","Cmp4","Cmp5","Last"]
    camp_rates = (filtered[camp_cols].mean() * 100).values
    camp_df = pd.DataFrame({"Campaign": camp_labels, "Acceptance Rate (%)": camp_rates})
    fig = px.bar(camp_df, x="Campaign", y="Acceptance Rate (%)", title="Campaign Acceptance Rates", color="Campaign")
    st.plotly_chart(fig, use_container_width=True)

with c6:
    resp_edu = filtered.groupby("Education")["Response"].mean().reset_index()
    resp_edu["Response"] = resp_edu["Response"] * 100
    resp_edu.columns = ["Education", "Response Rate (%)"]
    fig = px.bar(resp_edu.sort_values("Response Rate (%)", ascending=False),
                 x="Education", y="Response Rate (%)", title="Response Rate by Education", color="Education")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("🌍 Country & Segment Insights")
c7, c8 = st.columns(2)

with c7:
    fig = px.scatter(filtered.sample(min(3000, len(filtered)), random_state=42),
                     x="Income", y="Total_Spend", color="Education",
                     title="Income vs Total Spend", opacity=0.5)
    st.plotly_chart(fig, use_container_width=True)

with c8:
    country_spend = filtered.groupby("Country")["Total_Spend"].mean().reset_index()
    country_spend.columns = ["Country", "Avg Spend"]
    fig = px.bar(country_spend.sort_values("Avg Spend", ascending=False),
                 x="Country", y="Avg Spend", title="Avg Spend by Country", color="Country")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("🎯 Customer Segments")
seg_cols = ["Seg_HighIncome","Seg_YoungCustomer","Seg_CampResponder",
            "Seg_HighWebEngage","Seg_FamilyCustomer","Seg_HighSpender"]
seg_labels = ["High Income","Young","Camp Responder","High Web Engage","Family","High Spender"]
seg_counts = filtered[seg_cols].sum().values
seg_df = pd.DataFrame({"Segment": seg_labels, "Count": seg_counts})
fig = px.pie(seg_df, names="Segment", values="Count", title="Customer Segment Distribution")
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption("Built with ❤️ using Python, SQLite & Streamlit")