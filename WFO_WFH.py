import streamlit as st
import pandas as pd
from datetime import date
import calendar

# --- Page config ---
st.set_page_config(page_title="WFH/WFO Calculator", page_icon="🏠", layout="wide")

# --- Custom CSS ---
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
st.write("Calculate your monthly office days based on weekdays, holidays, leaves, and half-days.")

# --- Inputs ---
today = date.today()

# Month + Year + WFO Days in ONE ROW
col1, col2, col3 = st.columns(3)

with col1:
    month_names = list(calendar.month_name)[1:]
    selected_month_name = st.selectbox("Select Month", month_names, index=today.month - 1)
    month = month_names.index(selected_month_name) + 1

with col2:
    year = st.number_input("Enter Year", value=today.year, step=1)

with col3:
    weekday_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    selected_wfo_days = st.multiselect(
        "Select your WFO weekdays",
        weekday_options,
        default=["Monday", "Wednesday", "Thursday"]
    )

weekday_map = {day: i for i, day in enumerate(weekday_options)}
selected_weekday_indices = [weekday_map[day] for day in selected_wfo_days]

# --- Generate Working Days ---
_, days_in_month = calendar.monthrange(year, month)
all_dates = pd.date_range(start=f"{year}-{month:02d}-01", end=f"{year}-{month:02d}-{days_in_month}")
working_days = [d for d in all_dates if d.weekday() < 5]

total_working_days = len(working_days)

# --- Holidays ---
st.subheader("🏖️ Holidays")
num_holidays = st.number_input(
    "Enter number of holidays",
    min_value=0,
    max_value=total_working_days,
    value=0
)

adjusted_working_days = total_working_days - num_holidays

# --- Leaves ---
st.subheader("🗓️ Leaves")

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

    # ✅ ALWAYS disabled
    fallback_input = st.number_input(
        "Enter number of leave days (used if no dates selected)",
        min_value=0,
        max_value=adjusted_working_days,
        value=0,
        disabled=True
    )

    st.caption("This field is disabled when using calendar selection.")

    num_leaves = len(leave_days)

else:
    num_leaves = st.number_input(
        "Enter number of leave days",
        min_value=0,
        max_value=adjusted_working_days,
        value=0
    )
    leave_days = []

# --- Half Days ---
st.subheader("⏳ Half Days")
num_half_days = st.number_input(
    "Enter number of half days",
    min_value=0,
    max_value=total_working_days,
    value=0
)

st.caption("Half day = 0.5 working day")

# --- Final Working Days ---
final_working_days = adjusted_working_days - num_leaves - (num_half_days * 0.5)

# --- WFO Calculation ---
wfo_days_no_leave = len([
    d for d in working_days if d.weekday() in selected_weekday_indices
])

proportional_wfo = final_working_days * wfo_days_no_leave / total_working_days

total_office_days = int(proportional_wfo + 0.5)

total_wfh_days = final_working_days - total_office_days

# --- Results ---
st.markdown("### 📅 Monthly Summary")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Working Days", total_working_days)
col2.metric("Holidays", num_holidays)
col3.metric("Leaves", num_leaves)
col4.metric("Office Days (WFO)", total_office_days)
col5.metric("WFH Days", total_wfh_days)

st.markdown("---")

st.success(
    f"✅ For {selected_month_name} {year}: \n"
    f"- Total Working Days: **{total_working_days}**\n"
    f"- After Holidays: **{adjusted_working_days}**\n"
    f"- After Leaves & Half Days: **{final_working_days}**\n\n"
    f"👉 You will go to office **{total_office_days} days** and WFH for **{total_wfh_days} days.**"
)
