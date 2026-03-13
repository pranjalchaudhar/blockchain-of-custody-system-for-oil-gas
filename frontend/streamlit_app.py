import streamlit as st
import requests
import pandas as pd
import datetime
import os


BACKEND_URL = "http://127.0.0.1:5000"
CSV_FILE = "../backend/custody_records.csv"

st.set_page_config(
    page_title="CustodyChain | O&G Blockchain Custody System",
    layout="wide",
    page_icon="🛢️",
)


st.markdown("""
    <style>
        .main-title {
            font-size: 34px;
            font-weight: 800;
            color: #1E90FF;
            text-align: center;
            margin-top: -40px;
            margin-bottom: 25px;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            color: #888;
            font-size: 14px;
        }
        .stTabs [data-baseweb="tab-list"] {
            justify-content: center;
        }
        .stTabs [data-baseweb="tab"] {
            font-size: 18px;
            padding: 12px 24px;
        }
    </style>
""", unsafe_allow_html=True)


st.markdown('<h1 class="main-title">🛢️ Blockchain Chain of Custody System for Oil & Gas Sector</h1>', unsafe_allow_html=True)

# ---------------- NAVIGATION VIA TABS -----------------
tab1, tab2, tab3 = st.tabs(["➕ Add Record", "🔍 Verify Record", "📁 Off-Chain Records"])


# TAB 1: ADD RECORD
with tab1:
    st.header("➕ Add New Custody Record")

    with st.form("add_record_form"):
        col1, col2 = st.columns(2)
        with col1:
            sample_id = st.text_input("Sample ID (e.g. S001)")
            location = st.text_input("Location")
            collector = st.text_input("Collected By")
            sample_type = st.selectbox("Sample Type", ["Oil Residue", "Water Sample", "Sand Sample", "Debris"])
        with col2:
            quantity = st.number_input("Quantity Collected (liters/kg)", min_value=0.0, step=0.1)
            quality = st.selectbox("Sample Quality", ["Good", "Moderate", "Contaminated"])
            date_collected = st.date_input("Date Collected", datetime.date.today())
            time_collected = st.time_input("Time Collected", datetime.datetime.now().time())

        notes = st.text_area("Additional Notes (optional)")
        submit = st.form_submit_button("Add Record to Blockchain")

        if submit:
            if sample_id and location and collector:
                with st.spinner("Submitting record to blockchain... ⛓️"):
                    payload = {
                        "sample_id": sample_id,
                        "location": location,
                        "collected_by": collector,
                        "sample_type": sample_type,
                        "quantity": quantity,
                        "quality": quality,
                        "date": str(date_collected),
                        "time": str(time_collected),
                        "notes": notes
                    }
                    res = requests.post(f"{BACKEND_URL}/add_record", json=payload)

                if res.status_code == 200:
                    data = res.json()
                    st.success("✅ Record successfully added to blockchain!")
                    st.write(f"**Transaction Hash:** `{data['tx_hash']}`")
                    st.write(f"**Record Hash:** `{data['record_hash']}`")
                else:
                    st.error(f"❌ Error: {res.text}")
            else:
                st.warning("Please fill in all required fields (Sample ID, Location, Collector).")

# TAB 2: VERIFY RECORD
with tab2:
    st.header("🔍 Verify Record Authenticity")

    with st.form("verify_form"):
        col1, col2 = st.columns(2)
        with col1:
            sample_id = st.text_input("Sample ID to verify")
            location = st.text_input("Location")
            collector = st.text_input("Collected By")
            sample_type = st.selectbox("Sample Type", ["Oil Residue", "Water Sample", "Sand Sample", "Debris"])
        with col2:
            quantity = st.number_input("Quantity Collected", min_value=0.0, step=0.1)
            quality = st.selectbox("Sample Quality", ["Good", "Moderate", "Contaminated"])
            date_collected = st.date_input("Date Collected", datetime.date.today())
            time_collected = st.time_input("Time Collected", datetime.datetime.now().time())

        notes = st.text_area("Additional Notes (if any)")
        verify = st.form_submit_button("Verify Record")

        if verify:
            payload = {
                "sample_id": sample_id,
                "location": location,
                "collected_by": collector,
                "sample_type": sample_type,
                "quantity": quantity,
                "quality": quality,
                "date": str(date_collected),
                "time": str(time_collected),
                "notes": notes
            }

            with st.spinner("Checking record integrity on blockchain... 🔍"):
                res = requests.post(f"{BACKEND_URL}/verify_record", json=payload)

            if res.status_code == 200:
                data = res.json()
                if data["verified"]:
                    st.success("✅ Record is authentic and matches blockchain record.")
                    st.code(f"Record Hash: {data['computed_hash']}", language="text")
                else:
                    st.error("❌ Record has been tampered with or does not match blockchain.")
            else:
                st.error(f"Error from backend: {res.text}")


# TAB 3: OFF-CHAIN RECORDS
with tab3:
    st.header("📁 Off-Chain Custody Records")

    try:
        res = requests.get(f"{BACKEND_URL}/get_records")
        if res.status_code == 200:
            records = res.json()
            if isinstance(records, list) and len(records) > 0:
                df = pd.DataFrame(records)
                st.dataframe(df, use_container_width=True)
                st.download_button("📥 Download CSV", data=df.to_csv(index=False), file_name="custody_records.csv")
            else:
                st.info("No custody records available yet. Add some first.")
        else:
            st.error("Failed to fetch records from backend.")
    except Exception as e:
        st.error(f"Error fetching records: {e}")


st.markdown('<div class="footer">Developed as a Blockchain-based Transparency Solution for Oil & Gas Chain of Custody ⛓️</div>', unsafe_allow_html=True)
