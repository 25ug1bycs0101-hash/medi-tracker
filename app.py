"""Streamlit UI for the Campus First-Aid Medicine Stock & Expiry Tracker."""

from __future__ import annotations

from datetime import date, timedelta
import pandas as pd
import streamlit as st

import database as db

st.set_page_config(
    page_title="Campus First-Aid Medicine Tracker",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Clean medical/clinical light theme (high-contrast dark text on crisp light surfaces)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #102a43;
        --muted: #64748b;
        --blue: #176b87;
        --blue-dark: #15546d;
        --teal: #20a4a8;
        --line: #dce7ec;
        --surface: #ffffff;
    }

    html, body, [class*="css"] {
        font-family: "Manrope", "Segoe UI", sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 92% 4%, rgba(32, 164, 168, 0.10), transparent 22rem),
            linear-gradient(135deg, #f7fafb 0%, #eef5f7 100%);
        color: var(--ink);
    }

    .block-container {
        max-width: 1380px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f5f9fa 100%);
        border-right: 1px solid #dbe8ec;
        box-shadow: 8px 0 30px rgba(16, 42, 67, 0.04);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1.25rem;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: var(--ink) !important;
    }

    section[data-testid="stSidebar"] [role="radiogroup"] {
        gap: 0.35rem;
    }

    section[data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 0.55rem 0.7rem;
        transition: all 0.18s ease;
    }

    section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: #edf6f7;
        border-color: #d5e8eb;
    }

    section[data-testid="stSidebar"] [data-baseweb="radio"] {
        display: none;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #ffffff 0%, #fbfdfe 100%);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 8px 24px rgba(16, 42, 67, 0.06);
        min-height: 118px;
    }

    div[data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-weight: 600;
        letter-spacing: 0.01em;
    }

    div[data-testid="stMetricValue"] div {
        color: var(--ink) !important;
        font-weight: 800;
    }

    .main-header {
        position: relative;
        overflow: hidden;
        background: linear-gradient(115deg, #15546d 0%, #176b87 58%, #20a4a8 100%);
        color: #ffffff;
        padding: 24px 28px;
        border-radius: 16px;
        margin-bottom: 22px;
        box-shadow: 0 14px 34px rgba(21, 84, 109, 0.16);
    }

    .main-header::after {
        content: "";
        position: absolute;
        width: 210px;
        height: 210px;
        right: -70px;
        top: -110px;
        border-radius: 50%;
        border: 35px solid rgba(255, 255, 255, 0.08);
    }

    .main-header h1 {
        margin: 0;
        font-size: 1.9rem;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -0.02em;
    }

    .main-header p {
        margin: 6px 0 0 0;
        font-size: 0.95rem;
        color: #e0f2fe !important;
    }

    .stForm {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 22px;
        box-shadow: 0 10px 28px rgba(16, 42, 67, 0.06);
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stDateInput"] input,
    div[data-testid="stSelectbox"] > div {
        border-radius: 10px;
    }

    .stButton button,
    .stFormSubmitButton button,
    .stDownloadButton button {
        border-radius: 9px;
        border: 0;
        font-weight: 700;
        min-height: 44px;
        padding: 0.55rem 1rem;
    }

    .stButton button[kind="primary"],
    .stFormSubmitButton button[kind="primary"],
    .stDownloadButton button[kind="primary"] {
        background: linear-gradient(135deg, #176b87, #20a4a8);
        box-shadow: 0 8px 18px rgba(23, 107, 135, 0.16);
    }

    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        border: 1px solid var(--line);
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 8px 24px rgba(16, 42, 67, 0.05);
    }

    .stAlert {
        border-radius: 10px;
        border-width: 1px;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    h2, h3 {
        color: var(--ink);
        letter-spacing: -0.01em;
    }

    hr {
        border-color: #dde8ec;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .main-header {
            padding: 20px;
        }
        .main-header h1 {
            font-size: 1.45rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize database on startup
db.init_db()

UNITS = ["Tablets", "Capsules", "Bottles", "Strips", "Tubes", "Vials", "Sachets", "Boxes"]


def render_header(title: str, subtitle: str) -> None:
    """Render a consistent page header."""
    st.markdown(
        f"""
        <div class="main-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    """Render the main dashboard with summary metrics and charts."""
    render_header(
        "Campus First-Aid Medicine Inventory",
        "Real-time overview of medicine stock, expiry status, and reorder alerts.",
    )
    summary = db.get_stock_summary()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Medicine Batches", summary["total_batches"])
    col2.metric("Total Units in Stock", summary["total_units"])
    col3.metric("Total Unique Medicines", summary["unique_medicines"])

    col4, col5, col6 = st.columns(3)
    col4.metric("Expired Batches", summary["expired_batches"])
    col5.metric("Nearing Expiry (<=30 Days)", summary["nearing_expiry_batches"])
    col6.metric("Low-Stock Batches", summary["low_stock_batches"])

    st.divider()
    records = db.get_expiry_status_records()
    if not records:
        st.info("No medicine batches found. Use 'Add Medicine' in the sidebar to add stock.")
        return

    df = pd.DataFrame(records)
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Stock Quantity by Medicine")
        qty_by_med = df.groupby("medicine_name")["quantity"].sum().sort_values(ascending=False)
        st.bar_chart(qty_by_med, color="#1d6fa5")

    with chart_col2:
        st.subheader("Batches by Expiry Status")
        status_counts = df["expiry_status"].value_counts()
        st.bar_chart(status_counts, color="#0f3d6e")

    st.subheader("Current Inventory Snapshot")
    display_df = df[
        [
            "medicine_id",
            "medicine_name",
            "batch_number",
            "quantity",
            "unit",
            "expiry_date",
            "days_remaining",
            "expiry_status",
            "reorder_level",
            "storage_location",
        ]
    ].rename(
        columns={
            "medicine_id": "ID",
            "medicine_name": "Medicine Name",
            "batch_number": "Batch Number",
            "quantity": "Quantity",
            "unit": "Unit",
            "expiry_date": "Expiry Date",
            "days_remaining": "Days Remaining",
            "expiry_status": "Status",
            "reorder_level": "Reorder Level",
            "storage_location": "Storage Location",
        }
    )
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_add_medicine() -> None:
    """Render the Add Medicine Stock form."""
    render_header(
        "Add Medicine Stock",
        "Register a new medicine batch into the campus first-aid inventory.",
    )

    with st.form("add_medicine_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            medicine_name = st.text_input("Medicine Name *", placeholder="e.g., Paracetamol 500mg")
            batch_number = st.text_input("Batch Number *", placeholder="e.g., PCM-2026-01")
            quantity = st.number_input("Quantity *", min_value=0, step=1, value=0)
            unit = st.selectbox("Unit *", UNITS)
        with col2:
            expiry_date = st.date_input(
                "Expiry Date *",
                value=date.today() + timedelta(days=180),
            )
            reorder_level = st.number_input("Reorder Level *", min_value=0, step=1, value=10)
            storage_location = st.text_input(
                "Storage Location *",
                placeholder="e.g., Cabinet A - Shelf 2",
            )

        submitted = st.form_submit_button("Add Medicine Batch", type="primary")
        if submitted:
            ok, msg = db.add_medicine(
                medicine_name=medicine_name,
                batch_number=batch_number,
                quantity=int(quantity),
                unit=unit,
                expiry_date=expiry_date,
                reorder_level=int(reorder_level),
                storage_location=storage_location,
            )
            if ok:
                st.success(msg)
            else:
                st.error(msg)


def render_update_stock() -> None:
    """Render the Update Stock Quantities page."""
    render_header(
        "Update Stock Quantities",
        "Increase or decrease stock for a specific medicine batch.",
    )

    medicines = db.get_all_medicines()
    if not medicines:
        st.info("No medicine batches available. Add a medicine first.")
        return

    options = {
        f"{m['medicine_name']} | Batch: {m['batch_number']} | Available: {m['quantity']} {m['unit']} (Exp: {m['expiry_date']})": m
        for m in medicines
    }
    selected_label = st.selectbox("Select Medicine Batch", list(options.keys()))
    selected = options[selected_label]

    col1, col2, col3 = st.columns(3)
    col1.metric("Current Quantity", f"{selected['quantity']} {selected['unit']}")
    col2.metric("Reorder Level", selected["reorder_level"])
    col3.metric("Storage Location", selected["storage_location"])

    with st.form("update_stock_form"):
        action = st.radio("Action", ["Increase Stock", "Decrease Stock"], horizontal=True)
        amount = st.number_input("Quantity Change", min_value=1, step=1, value=1)
        submitted = st.form_submit_button("Update Stock", type="primary")

        if submitted:
            delta = int(amount) if action == "Increase Stock" else -int(amount)
            ok, msg = db.update_stock_quantity(selected["medicine_id"], delta)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


def render_search_medicine() -> None:
    """Render the Search Medicines page."""
    render_header(
        "Search Medicines",
        "Find medicines by name across all batches and storage locations.",
    )

    query = st.text_input("Search by Medicine Name", placeholder="Type medicine name...")
    if not query.strip():
        st.info("Enter a medicine name above to search.")
        return

    results = db.search_medicines(query)
    if not results:
        st.warning(f"No medicine found matching '{query.strip()}'.")
        return

    st.success(f"Found {len(results)} matching batch(es).")
    df = pd.DataFrame(results).rename(
        columns={
            "medicine_id": "ID",
            "medicine_name": "Medicine Name",
            "batch_number": "Batch Number",
            "quantity": "Quantity",
            "unit": "Unit",
            "expiry_date": "Expiry Date",
            "reorder_level": "Reorder Level",
            "storage_location": "Storage Location",
        }
    )
    st.dataframe(df, use_container_width=True, hide_index=True)


def _style_expiry_row(row: pd.Series) -> list[str]:
    """Apply Red / Orange / Green row styling based on expiry status."""
    status = row["Status"]
    if status == "Expired":
        color = "background-color: #fde8e8; color: #9b1c1c;"
    elif status == "Expiring Within 30 Days":
        color = "background-color: #fef3c7; color: #92400e;"
    else:
        color = "background-color: #def7ec; color: #03543f;"
    return [color] * len(row)


def render_expiry_tracker() -> None:
    """Render the Expiry Tracker page with colour indicators."""
    render_header(
        "Expiry Tracker",
        "Monitor expired batches, batches expiring within 30 days, and valid stock.",
    )

    records = db.get_expiry_status_records()
    if not records:
        st.info("No medicine batches in inventory.")
        return

    df = pd.DataFrame(records)[
        [
            "medicine_name",
            "batch_number",
            "quantity",
            "unit",
            "expiry_date",
            "days_remaining",
            "expiry_status",
        ]
    ].rename(
        columns={
            "medicine_name": "Medicine Name",
            "batch_number": "Batch Number",
            "quantity": "Quantity",
            "unit": "Unit",
            "expiry_date": "Expiry Date",
            "days_remaining": "Days Remaining",
            "expiry_status": "Status",
        }
    )

    filter_status = st.multiselect(
        "Filter by Status",
        ["Expired", "Expiring Within 30 Days", "Valid"],
        default=["Expired", "Expiring Within 30 Days", "Valid"],
    )
    filtered = df[df["Status"].isin(filter_status)]

    if filtered.empty:
        st.info("No records match the selected status filter.")
        return

    styled = filtered.style.apply(_style_expiry_row, axis=1)
    st.dataframe(styled, use_container_width=True, hide_index=True)


def render_low_stock() -> None:
    """Render the Low-Stock Alert page."""
    render_header(
        "Low-Stock Alerts",
        "Medicines where available quantity is less than or equal to the reorder level.",
    )

    low_stock = db.get_low_stock_medicines()
    if not low_stock:
        st.success("All medicine batches are above their reorder levels.")
        return

    st.warning(f"{len(low_stock)} batch(es) require restocking.")
    df = pd.DataFrame(low_stock)[
        [
            "medicine_name",
            "batch_number",
            "quantity",
            "reorder_level",
            "storage_location",
        ]
    ].rename(
        columns={
            "medicine_name": "Medicine Name",
            "batch_number": "Batch Number",
            "quantity": "Available Quantity",
            "reorder_level": "Reorder Level",
            "storage_location": "Storage Location",
        }
    )
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_stock_reports() -> None:
    """Render Stock Summary Reports and CSV download."""
    render_header(
        "Stock Summary Reports",
        "Comprehensive inventory metrics, visual breakdown, and CSV export.",
    )

    summary = db.get_stock_summary()
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Medicine Batches", summary["total_batches"])
    c2.metric("Total Units in Stock", summary["total_units"])
    c3.metric("Total Unique Medicines", summary["unique_medicines"])

    c4, c5, c6 = st.columns(3)
    c4.metric("Total Expired Batches", summary["expired_batches"])
    c5.metric("Total Batches Nearing Expiry", summary["nearing_expiry_batches"])
    c6.metric("Total Low-Stock Batches", summary["low_stock_batches"])

    records = db.get_expiry_status_records()
    if not records:
        st.info("No data available to generate reports.")
        return

    df = pd.DataFrame(records)
    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Complete Stock Report (CSV)",
        data=csv_data,
        file_name=f"medicine_stock_report_{date.today().isoformat()}.csv",
        mime="text/csv",
        type="primary",
    )

    st.subheader("Stock by Storage Location")
    loc_chart = df.groupby("storage_location")["quantity"].sum()
    st.bar_chart(loc_chart, color="#1d6fa5")


def main() -> None:
    """Main application router."""
    st.sidebar.markdown(
        """
        <div style="text-align:center;padding:8px 4px 18px;">
            <div style="width:58px;height:58px;margin:0 auto 10px;border-radius:16px;
                        display:grid;place-items:center;background:linear-gradient(135deg,#176b87,#20a4a8);
                        box-shadow:0 10px 24px rgba(23,107,135,.20);font-size:29px;">🏥</div>
            <div style="font-size:1.15rem;font-weight:800;letter-spacing:-0.02em;">First-Aid Tracker</div>
            <div style="font-size:.78rem;color:#64748b;margin-top:3px;">Campus Inventory</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Add Medicine",
            "Update Stock",
            "Search Medicine",
            "Expiry Tracker",
            "Low Stock",
            "Stock Reports",
        ],
    )

    st.sidebar.divider()
    st.sidebar.info("Note: This application is only for inventory management, not medical advice.")

    if page == "Dashboard":
        render_dashboard()
    elif page == "Add Medicine":
        render_add_medicine()
    elif page == "Update Stock":
        render_update_stock()
    elif page == "Search Medicine":
        render_search_medicine()
    elif page == "Expiry Tracker":
        render_expiry_tracker()
    elif page == "Low Stock":
        render_low_stock()
    elif page == "Stock Reports":
        render_stock_reports()


if __name__ == "__main__":
    main()
