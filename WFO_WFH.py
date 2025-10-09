import streamlit as st
import pandas as pd
from datetime import date
import calendar
import math

# --- Page config ---
st.set_page_config(page_title="WFH/WFO Calculator", page_icon="🏠", layout="centered")

# --- Custom CSS for pastel theme ---
st.markdown("""
<style>
body {
    background-color: #fef9f9;
}
h1 {
    color: #4a4a4a;
    text-align: center;
}
.css-1d391kg {
    background-color: #fff0f5;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 2px 2px 10px #f0e6f6;
}
h2, h3, h4 {
    color: #555555;
}
.stAlert > div:first-child {
    background-color: #e6f7ff !important;
    border-left: 6px solid #a0e7e5 !important;
}
</style>
""", unsafe_allow_html=True)

# --- Title ---
st.title("🏠 WFH / WFO Calculator")
st.write("Calculate your monthly office days automatically based on weekly policy and leaves.")

# --- Step 1: Inputs ---
today = date.today()
month = st.selectbox("Select Month", range(1, 13), index=today.month - 1)
year = st.number_input("Enter Year", value=today.year, step=1)
office_days_per_week = st.number_input("Office days per week", min_value=1, max_value=5, value=3)

# --- Step 2: Generate working days ---
_, days_in_month = calendar.monthrange(year, month)
all_dates = pd.date_range(start=f"{year}-{month:02d}-01", end=f"{year}-{month:02d}-{days_in_month}")
working_days = [d for d in all_dates if d.weekday() < 5]  # Monday–Friday only
total_working_days = len(working_days)

# --- Step 3: Input method for leaves ---
st.subheader("🗓️ Select or Input Leave Days")

leave_option = st.radio(
    "How would you like to specify your leaves?",
    ["Select from calendar", "Enter number of leaves"],
    horizontal=True
)

if leave_option == "Select from calendar":
    leave_days = st.multiselect(
        "Select your leave days:",
        options=working_days,
        format_func=lambda d: d.strftime("%a, %d %b %Y")
    )
    num_leaves = len(leave_days)

else:
    num_leaves = st.number_input("Enter number of leave days", min_value=0, max_value=total_working_days, value=0)
    leave_days = []  # Not used in this case

# --- Step 4: Compute WFO/WFH days ---
total_working_days_after_leave = total_working_days - num_leaves

# Total WFO days if no leave
total_office_days_no_leave = office_days_per_week * math.ceil(total_working_days / 5)

# Adjust for leaves
proportional_wfo = total_working_days_after_leave * total_office_days_no_leave / total_working_days

# Round rule: >= .5 → ceil, else floor
integer_part = math.floor(proportional_wfo)
decimal_part = proportional_wfo - integer_part
if decimal_part >= 0.5:
    total_office_days = integer_part + 1
else:
    total_office_days = integer_part

total_wfh_days = total_working_days_after_leave - total_office_days

# --- Step 5: Display Results ---
st.markdown("### 📅 Monthly Summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Working Days", total_working_days)
col2.metric("Leaves", num_leaves)
col3.metric("Office Days (WFO)", total_office_days)
col4.metric("WFH Days", total_wfh_days)

st.markdown("---")
st.success(
    f"✅ For {calendar.month_name[month]} {year}, you need to go to office **{total_office_days} days** "
    f"and can WFH for **{total_wfh_days} days.**"
)

