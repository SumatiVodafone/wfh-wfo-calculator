import streamlit as st
import pandas as pd
from datetime import date
import calendar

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
st.write("Calculate your monthly office days automatically based on selected weekdays and leaves. WFO days are prorated based on your weekday selection.")

# --- Step 1: Inputs ---
today = date.today()
month = st.selectbox("Select Month", range(1, 13), index=today.month - 1)
year = st.number_input("Enter Year", value=today.year, step=1)

# --- WFO Weekday Selection ---
weekday_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
selected_wfo_days = st.multiselect("Select your WFO weekdays", weekday_options, default=["Monday", "Wednesday", "Thursday"])
weekday_map = {day: i for i, day in enumerate(weekday_options)}
selected_weekday_indices = [weekday_map[day] for day in selected_wfo_days]

# --- Generate Working Days ---
_, days_in_month = calendar.monthrange(year, month)
all_dates = pd.date_range(start=f"{year}-{month:02d}-01", end=f"{year}-{month:02d}-{days_in_month}")
working_days = [d for d in all_dates if d.weekday() < 5]  # Monday–Friday only
total_working_days = len(working_days)

# --- Leave Input ---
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
    # Use number of leaves from calendar if any, else fallback to manual input
    if len(leave_days) == 0:
        num_leaves = st.number_input("Enter number of leave days", min_value=0, max_value=total_working_days, value=0)
    else:
        num_leaves = len(leave_days)
else:
    num_leaves = st.number_input("Enter number of leave days", min_value=0, max_value=total_working_days, value=0)
    leave_days = []

# --- Prorated WFO/WFH Calculation ---
# Step 1: Identify WFO weekdays in the month
wfo_day_candidates = [d for d in working_days if d.weekday() in selected_weekday_indices]

# Step 2: Apply leaves
if leave_option == "Enter number of leaves" or len(leave_days) == 0:
    # No calendar selection, subtract number of leaves proportionally
    total_working_days_after_leave = total_working_days - num_leaves
    total_office_days_no_leave = len(wfo_day_candidates)
    proportional_wfo = total_working_days_after_leave * total_office_days_no_leave / total_working_days
    # Round rule: >= .5 → ceil, else floor
    integer_part = int(proportional_wfo)
    decimal_part = proportional_wfo - integer_part
    if decimal_part >= 0.5:
        total_office_days = integer_part + 1
    else:
        total_office_days = integer_part
else:
    # Calendar selection
    wfo_day_candidates_after_leave = [d for d in wfo_day_candidates if d not in leave_days]
    total_office_days = len(wfo_day_candidates_after_leave)

total_wfh_days = (total_working_days - num_leaves) - total_office_days

# --- Display Results ---
st.markdown("### 📅 Monthly Summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Working Days", total_working_days)
col2.metric("Leaves", num_leaves)
col3.metric("Office Days (WFO)", total_office_days)
col4.metric("WFH Days", total_wfh_days)

st.markdown("---")
st.success(
    f"✅ For {calendar.month_name[month]} {year}, based on your selected weekdays, you will go to office **{total_office_days} days** "
    f"and WFH for **{total_wfh_days} days.**"
)
