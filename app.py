"""
Helpdesk Ticket Dashboard (Streamlit + MySQL)

Run:
    streamlit run app.py

Reads the helpdesk_db database you built with schema.sql + seed_data.sql.
Enter your MySQL password in the sidebar (or set the DB_PASSWORD environment variable).
"""

import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

st.set_page_config(page_title="Helpdesk Ticket Dashboard", page_icon="🎫", layout="wide")

# ---------------------------------------------------------------- connection
st.sidebar.header("Database connection")
host = st.sidebar.text_input("Host", os.getenv("DB_HOST", "localhost"))
port = st.sidebar.number_input("Port", value=int(os.getenv("DB_PORT", 3306)), step=1)
user = st.sidebar.text_input("User", os.getenv("DB_USER", "root"))
password = st.sidebar.text_input("Password", os.getenv("DB_PASSWORD", ""), type="password")
database = st.sidebar.text_input("Database", os.getenv("DB_NAME", "helpdesk_db"))

# Optional: a full SQLAlchemy URL overrides the fields above (handy for testing)
DB_URL = os.getenv("DB_URL")


@st.cache_data(ttl=300, show_spinner="Loading data...")
def load_tables(host, port, user, password, database, db_url):
    if db_url:
        engine = create_engine(db_url)
    else:
        url = URL.create("mysql+pymysql", username=user, password=password,
                         host=host, port=int(port), database=database)
        engine = create_engine(url)
    with engine.connect() as conn:
        tickets = pd.read_sql(text("SELECT * FROM tickets"), conn,
                              parse_dates=["created_at", "resolved_at"])
        users = pd.read_sql(text("SELECT * FROM users"), conn)
        techs = pd.read_sql(text("SELECT * FROM technicians"), conn)
        cats = pd.read_sql(text("SELECT * FROM categories"), conn)
    return tickets, users, techs, cats


st.title("🎫 Helpdesk Ticket Dashboard")

if not password and not DB_URL:
    st.info("Enter your MySQL password in the sidebar to load the data.")
    st.stop()

try:
    tickets, users, techs, cats = load_tables(host, port, user, password, database, DB_URL)
except Exception as e:  # show a readable message instead of a stack trace
    st.error(f"Could not load data: {e}")
    st.caption("Check that MySQL is running, the password is right, and you ran "
               "schema.sql and seed_data.sql.")
    st.stop()

if tickets.empty:
    st.warning("The tickets table is empty. Run seed_data.sql first.")
    st.stop()

# ---------------------------------------------------------------- join + derive
df = (
    tickets
    .merge(users.rename(columns={"name": "requester"}), on="user_id", how="left")
    .merge(cats.rename(columns={"name": "category"}), on="category_id", how="left")
    .merge(techs.rename(columns={"name": "technician", "specialty": "tech_specialty"}),
           on="tech_id", how="left")
)
df["technician"] = df["technician"].fillna("Unassigned")
df["resolution_hours"] = (df["resolved_at"] - df["created_at"]).dt.total_seconds() / 3600

# ---------------------------------------------------------------- filters
st.sidebar.header("Filters")
min_d, max_d = df["created_at"].min().date(), df["created_at"].max().date()
date_range = st.sidebar.date_input("Created between", (min_d, max_d),
                                   min_value=min_d, max_value=max_d)
sel_cats = st.sidebar.multiselect("Category", sorted(df["category"].unique()),
                                  default=sorted(df["category"].unique()))
sel_pri = st.sidebar.multiselect("Priority", ["Critical", "High", "Medium", "Low"],
                                 default=["Critical", "High", "Medium", "Low"])

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:  # user has only picked one date so far
    start = end = date_range[0] if isinstance(date_range, tuple) else date_range

f = df[
    (df["created_at"].dt.date >= start)
    & (df["created_at"].dt.date <= end)
    & (df["category"].isin(sel_cats))
    & (df["priority"].isin(sel_pri))
]

if f.empty:
    st.warning("No tickets match these filters.")
    st.stop()

resolved = f[f["resolved_at"].notna()]

# ---------------------------------------------------------------- KPIs
open_count = int(f["status"].isin(["Open", "In Progress"]).sum())
pw_share = 100 * (f["category"] == "Password Reset").mean()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total tickets", f"{len(f):,}")
c2.metric("Still open", f"{open_count:,}")
c3.metric("Avg resolution (hrs)", f"{resolved['resolution_hours'].mean():.1f}" if len(resolved) else "n/a")
c4.metric("Password resets", f"{pw_share:.0f}% of tickets")

st.divider()

# ---------------------------------------------------------------- charts
left, right = st.columns(2)

with left:
    st.subheader("Tickets per category")
    st.bar_chart(f["category"].value_counts().rename("tickets"), horizontal=True)

with right:
    st.subheader("Average resolution time by category (hours)")
    by_cat = resolved.groupby("category")["resolution_hours"].mean().round(1).sort_values()
    st.bar_chart(by_cat.rename("avg hours"), horizontal=True)

left, right = st.columns(2)

with left:
    st.subheader("Tickets per month")
    monthly = f.groupby(f["created_at"].dt.to_period("M").astype(str)).size().rename("tickets")
    st.line_chart(monthly)

with right:
    st.subheader("Tickets by day of week")
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_day = f["created_at"].dt.day_name().value_counts().reindex(days, fill_value=0)
    st.bar_chart(by_day.rename("tickets"))

left, right = st.columns(2)

with left:
    st.subheader("Technician workload and speed")
    tech = (resolved.groupby("technician")
            .agg(tickets_resolved=("ticket_id", "count"),
                 avg_hours=("resolution_hours", "mean"))
            .round(1).sort_values("tickets_resolved", ascending=False))
    st.dataframe(tech, width="stretch")

with right:
    st.subheader("Priority breakdown")
    order = ["Critical", "High", "Medium", "Low"]
    pri = f["priority"].value_counts().reindex(order, fill_value=0)
    st.bar_chart(pri.rename("tickets"))

# ---------------------------------------------------------------- insights
st.divider()
st.subheader("Key findings")
top_cat = f["category"].value_counts().idxmax()
slowest = by_cat.idxmax() if len(by_cat) else "n/a"
busiest_day = by_day.idxmax()
st.markdown(
    f"- **{top_cat}** is the most common ticket type "
    f"({100 * (f['category'] == top_cat).mean():.0f}% of tickets).\n"
    f"- **{slowest}** takes the longest to resolve "
    f"({by_cat.max() if len(by_cat) else 0:.1f} hours on average).\n"
    f"- **{busiest_day}** is the busiest day of the week.\n"
    f"- Password resets are {pw_share:.0f}% of tickets, so a self-service reset "
    f"portal could noticeably reduce helpdesk workload."
)

# ---------------------------------------------------------------- open tickets
st.subheader("Open and in-progress tickets (oldest first)")
open_df = f[f["status"].isin(["Open", "In Progress"])].sort_values("created_at")
st.dataframe(
    open_df[["ticket_id", "requester", "department", "category", "priority",
             "status", "technician", "created_at"]],
    width="stretch", hide_index=True,
)
