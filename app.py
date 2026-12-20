
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import date, timedelta

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="MoodBloom",
    page_icon="🌷",
    layout="wide"
)

# --------------------------------
# 2. SESSION DATA
# --------------------------------

if "entries" not in st.session_state:
    st.session_state.entries = pd.DataFrame(
        columns=["Date", "Mood", "Note"]
    )

# --------------------------------
# 3. MOOD OPTIONS
# --------------------------------

moods = [
    "Happy",
    "Okay",
    "Neutral",
    "Stressed",
    "Sad"
]

# --------------------------------
# 4. WEBSITE HEADER
# --------------------------------

st.title("🌷 MoodBloom")
st.subheader("Track your day. Understand your patterns.")

st.write(
    "A simple mood journal that helps you record "
    "daily moods and explore your records through graphs."
)

st.divider()

# --------------------------------
# 5. SIDEBAR
# --------------------------------

st.sidebar.title("🌷 MoodBloom")
st.sidebar.write("Your personal mood journal")

# --------------------------------
# 6. DAILY MOOD ENTRY
# --------------------------------

st.header("📝 Record Your Daily Mood")

with st.form("mood_form"):

    selected_date = st.date_input(
        "Select Date",
        value=date.today()
    )

    selected_mood = st.selectbox(
        "How was your day?",
        moods
    )

    note = st.text_area(
        "Write a short note (optional)",
        placeholder="Write something about your day..."
    )

    submitted = st.form_submit_button("Save Mood")

    if submitted:

        new_entry = pd.DataFrame([{
            "Date": selected_date,
            "Mood": selected_mood,
            "Note": note
        }])

        st.session_state.entries = pd.concat(
            [
                st.session_state.entries,
                new_entry
            ],
            ignore_index=True
        )

        st.success("Your mood entry has been saved!")

st.divider()

# --------------------------------
# 7. DASHBOARD
# --------------------------------

st.header("📊 Mood Dashboard")

# SAMPLE DATA

if st.button("Load Sample Data"):

    sample_dates = [
        date.today() - timedelta(days=i)
        for i in range(9, -1, -1)
    ]

    sample_moods = [
        "Happy", "Okay", "Neutral", "Happy",
        "Stressed", "Okay", "Sad", "Happy",
        "Neutral", "Okay"
    ]

    st.session_state.entries = pd.DataFrame({
        "Date": sample_dates,
        "Mood": sample_moods,
        "Note": ["Sample entry"] * 10
    })

    st.rerun()

df = st.session_state.entries.copy()

if not df.empty:

    df["Date"] = pd.to_datetime(df["Date"])

    # --------------------------------
    # 8. SUMMARY
    # --------------------------------

    total_entries = len(df)
    common_mood = df["Mood"].mode()[0]

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Mood Entries",
        total_entries
    )

    col2.metric(
        "Most Common Mood",
        common_mood
    )

    st.divider()

    # --------------------------------
    # 9. MOOD FREQUENCY BAR GRAPH
    # --------------------------------

    st.subheader("📊 Mood Frequency")

    mood_counts = (
        df["Mood"]
        .value_counts()
        .reindex(moods, fill_value=0)
    )

    fig1, ax1 = plt.subplots()

    ax1.bar(
        mood_counts.index,
        mood_counts.values
    )

    ax1.set_xlabel("Mood")
    ax1.set_ylabel("Number of Entries")
    ax1.set_title("Mood Frequency")

    plt.xticks(rotation=20)

    st.pyplot(fig1)
    plt.close(fig1)

    # --------------------------------
    # 10. MOOD DISTRIBUTION PIE CHART
    # --------------------------------

    st.subheader("🥧 Mood Distribution")

    nonzero = mood_counts[mood_counts > 0]

    fig2, ax2 = plt.subplots()

    ax2.pie(
        nonzero.values,
        labels=nonzero.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax2.set_title("Mood Distribution")

    st.pyplot(fig2)
    plt.close(fig2)

    # --------------------------------
    # 11. MOOD TIMELINE
    # --------------------------------

    st.subheader("📈 Mood Patterns Over Time")

    mood_order = {
        mood: i for i, mood in enumerate(moods)
    }

    df["Mood_Index"] = df["Mood"].map(mood_order)

    fig3, ax3 = plt.subplots()

    ax3.scatter(
        df["Date"],
        df["Mood_Index"]
    )

    ax3.set_yticks(np.arange(len(moods)))
    ax3.set_yticklabels(moods)

    ax3.set_xlabel("Date")
    ax3.set_ylabel("Recorded Mood")
    ax3.set_title("Daily Mood Timeline")

    plt.xticks(rotation=30)

    st.pyplot(fig3)
    plt.close(fig3)

    st.divider()

    # --------------------------------
    # 12. MOOD HISTORY
    # --------------------------------

    st.subheader("📅 Mood History")

    st.dataframe(
        df[["Date", "Mood", "Note"]],
        use_container_width=True
    )

    # --------------------------------
    # 13. DOWNLOAD CSV
    # --------------------------------

    csv_data = df[
        ["Date", "Mood", "Note"]
    ].to_csv(index=False)

    st.download_button(
        label="⬇️ Download Mood Records",
        data=csv_data,
        file_name="mood_records.csv",
        mime="text/csv"
    )

    # --------------------------------
    # 14. DELETE ENTRY
    # --------------------------------

    st.subheader("Delete a Mood Entry")

    delete_index = st.selectbox(
        "Select an entry to delete",
        df.index,
        format_func=lambda i:
            f"{df.loc[i, 'Date'].date()} - "
            f"{df.loc[i, 'Mood']}"
    )

    if st.button("Delete Selected Entry"):

        st.session_state.entries = (
            st.session_state.entries.drop(
                index=delete_index
            ).reset_index(drop=True)
        )

        st.rerun()

else:

    st.info(
        "No mood entries available. "
        "Record your mood or load sample data."
    )

# --------------------------------
# 15. CSV IMPORT
# --------------------------------

st.sidebar.divider()

st.sidebar.subheader("Import Previous Records")

uploaded_file = st.sidebar.file_uploader(
    "Upload a mood CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    if st.sidebar.button("Import CSV"):

        try:

            imported = pd.read_csv(uploaded_file)

            required = {"Date", "Mood", "Note"}

            if not required.issubset(imported.columns):

                st.sidebar.error(
                    "CSV must contain Date, Mood and Note columns."
                )

            elif not imported["Mood"].isin(moods).all():

                st.sidebar.error(
                    "CSV contains invalid mood labels."
                )

            else:

                imported["Date"] = pd.to_datetime(
                    imported["Date"],
                    errors="raise"
                ).dt.date

                st.session_state.entries = imported[
                    ["Date", "Mood", "Note"]
                ].reset_index(drop=True)

                st.sidebar.success(
                    "Records imported successfully!"
                )

                st.rerun()

        except Exception:

            st.sidebar.error(
                "Please check your CSV file."
            )
