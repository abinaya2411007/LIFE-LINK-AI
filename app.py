
import streamlit as st
import pandas as pd
import plotly.express as px
import tempfile
import os
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from accident_detection import analyze_video
from emergency_response import prepare_emergency_alert
from database import initialize_database, save_incident, get_incidents
from location_service import create_accident_map, validate_coordinates
from streamlit_folium import st_folium


# =====================================
# PDF GENERATION FUNCTION
# =====================================

def create_pdf_report(dataframe, search_text, severity_filter, status_filter):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#12345A"),
        alignment=TA_CENTER,
        spaceAfter=12
    )

    normal_style = ParagraphStyle(
        "ReportText",
        parent=styles["Normal"],
        fontSize=9,
        leading=13
    )

    cell_style = ParagraphStyle(
        "CellStyle",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    story = []

    story.append(
        Paragraph("LIFE-LINK AI", title_style)
    )

    story.append(
        Paragraph(
            "Intelligent Accident Detection and Emergency Response System",
            ParagraphStyle(
                "Subtitle",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph("<b>Incident Reports</b>", styles["Heading2"])
    )

    story.append(
        Paragraph(
            "Generated On: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"Total Records: {len(dataframe)}",
            normal_style
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            f"Search: {escape(search_text if search_text else 'All')}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"Severity Filter: {escape(severity_filter)}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"Status Filter: {escape(status_filter)}",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # TABLE DATA

    headers = list(dataframe.columns)

    table_data = [
        [
            Paragraph(f"<b>{escape(str(header))}</b>", cell_style)
            for header in headers
        ]
    ]

    for _, row in dataframe.iterrows():

        table_data.append([
            Paragraph(
                escape(str(value if pd.notna(value) else "")),
                cell_style
            )
            for value in row
        ])

    page_width = landscape(A4)[0] - 30 * mm

    column_widths = [
        page_width * 0.15,
        page_width * 0.23,
        page_width * 0.15,
        page_width * 0.17,
        page_width * 0.30
    ]

    report_table = Table(
        table_data,
        colWidths=column_widths,
        repeatRows=1
    )

    report_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#12345A")),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("LEFTPADDING", (0, 0), (-1, -1), 5),

            ("RIGHTPADDING", (0, 0), (-1, -1), 5),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F0F4F8")])
        ])
    )

    story.append(report_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Academic Prototype - Emergency notifications are simulated. "
            "Video analysis is motion-based and requires manual verification.",
            normal_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="LIFE-LINK AI",
    page_icon="🚑",
    layout="wide"
)

initialize_database()


# =====================================
# CUSTOM DESIGN
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FC;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #12345A;
}

.subtitle {
    color: #60758B;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 12px;
    border-left: 4px solid #168AAD;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.stButton button {
    background-color: #12345A;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="main-title">🚑 LIFE-LINK AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent Accident Detection & Emergency Response System'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🚑 LIFE-LINK AI")
st.sidebar.caption("Emergency Response Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Accident Detection",
        "Emergency Response",
        "Incident Reports"
    ]
)

st.sidebar.divider()
st.sidebar.success("Dashboard: Active")
st.sidebar.info("Prototype Mode: Emergency alerts are simulated.")


# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    st.subheader("Emergency Control Dashboard")

    records = get_incidents()

    if records:

        reports_df = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Location",
                "Severity",
                "Status",
                "Created At"
            ]
        )

        total_incidents = len(reports_df)

        verified_incidents = reports_df[
            reports_df["Status"].str.contains(
                "Verified", case=False, na=False
            )
        ].shape[0]

        critical_incidents = reports_df[
            reports_df["Severity"].isin(["High", "Critical"])
        ].shape[0]

        pending_incidents = reports_df[
            reports_df["Status"].str.contains(
                "Pending", case=False, na=False
            )
        ].shape[0]

    else:

        reports_df = pd.DataFrame(
            columns=[
                "Incident ID",
                "Location",
                "Severity",
                "Status",
                "Created At"
            ]
        )

        total_incidents = 0
        verified_incidents = 0
        critical_incidents = 0
        pending_incidents = 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Incidents", total_incidents)
    col2.metric("Verified Incidents", verified_incidents)
    col3.metric("High / Critical", critical_incidents)
    col4.metric("Pending Alerts", pending_incidents)

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Severity Distribution")

        if not reports_df.empty:

            severity_df = (
                reports_df["Severity"]
                .value_counts()
                .reset_index()
            )

            severity_df.columns = ["Severity", "Incidents"]

            fig = px.bar(
                severity_df,
                x="Severity",
                y="Incidents",
                color="Severity",
                title="Incidents by Severity",
                text="Incidents"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("No incident data available yet.")

    with right:

        st.subheader("Incident Status Overview")

        if not reports_df.empty:

            status_df = (
                reports_df["Status"]
                .value_counts()
                .reset_index()
            )

            status_df.columns = ["Status", "Incidents"]

            fig = px.pie(
                status_df,
                names="Status",
                values="Incidents",
                hole=0.55,
                title="Incident Status Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("No incident status data available.")

    st.divider()

    st.subheader("Recent Incident Activity")

    if not reports_df.empty:

        st.dataframe(
            reports_df.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No incidents have been recorded yet.")

    st.divider()

    st.subheader("System Information")

    info1, info2, info3 = st.columns(3)

    info1.success("Emergency Dashboard: Active")
    info2.success("SQLite Database: Connected")
    info3.warning("Notifications: Simulation Only")

    st.caption(
        "Statistics are retrieved from the local SQLite database. "
        "Response services are not connected."
    )


# =====================================
# ACCIDENT DETECTION
# =====================================

elif page == "Accident Detection":

    st.subheader("AI-Assisted Accident Detection")

    st.write(
        "Upload road footage for preliminary video-motion analysis."
    )

    uploaded_file = st.file_uploader(
        "Upload Road Video",
        type=["mp4", "avi", "mov"]
    )

    if uploaded_file:

        st.video(uploaded_file)

        if st.button("Analyze Video"):

            temp_path = None

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=os.path.splitext(uploaded_file.name)[1]
                ) as temp_file:

                    temp_file.write(uploaded_file.getbuffer())
                    temp_path = temp_file.name

                with st.spinner("Analyzing video..."):

                    result = analyze_video(temp_path)

                if "error" in result:

                    st.error(result["error"])

                else:

                    st.success(
                        "Video analysis completed successfully!"
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Frames Processed",
                        result["frames_processed"]
                    )

                    col2.metric(
                        "Video Duration",
                        f'{result["duration_seconds"]} seconds'
                    )

                    col3, col4 = st.columns(2)

                    col3.metric(
                        "Average Motion",
                        result["average_motion"]
                    )

                    col4.metric(
                        "Peak Motion",
                        result["peak_motion"]
                    )

                    st.warning(
                        "Operator review required. "
                        "Motion analysis alone cannot confirm an accident."
                    )

            except Exception as error:

                st.error(f"Video analysis failed: {error}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    else:

        st.info(
            "Upload an MP4, AVI or MOV video to begin analysis."
        )


# =====================================
# EMERGENCY RESPONSE
# =====================================

elif page == "Emergency Response":

    st.subheader("Emergency Response Coordination")

    st.write(
        "Enter incident details and accident coordinates."
    )

    if "emergency_submission" not in st.session_state:
        st.session_state.emergency_submission = None

    with st.form("incident_form"):

        incident_id = st.text_input(
            "Incident ID",
            placeholder="Example: LL005"
        )

        location = st.text_input(
            "Accident Location",
            placeholder="Example: Coimbatore"
        )

        col1, col2 = st.columns(2)

        with col1:

            latitude = st.text_input(
                "Latitude",
                placeholder="11.0168"
            )

        with col2:

            longitude = st.text_input(
                "Longitude",
                placeholder="76.9558"
            )

        severity = st.selectbox(
            "Incident Severity",
            ["Low", "Medium", "High", "Critical"]
        )

        description = st.text_area("Incident Details")

        verified = st.checkbox(
            "I have manually verified this incident"
        )

        submit = st.form_submit_button(
            "Prepare Emergency Alert"
        )

    if submit:

        if not incident_id.strip():

            st.error("Please enter an Incident ID.")

        elif not location.strip():

            st.error("Please enter the accident location.")

        elif not validate_coordinates(latitude, longitude):

            st.error("Enter valid latitude and longitude.")

        else:

            result = prepare_emergency_alert(
                incident_id,
                location,
                severity,
                description,
                verified
            )

            database_saved = False

            if result["success"]:

                database_saved = save_incident(
                    incident_id,
                    location,
                    float(latitude),
                    float(longitude),
                    severity,
                    description,
                    result["alert"]["status"]
                )

            st.session_state.emergency_submission = {
                "incident_id": incident_id,
                "location": location,
                "latitude": float(latitude),
                "longitude": float(longitude),
                "result": result,
                "database_saved": database_saved
            }

    submission = st.session_state.emergency_submission

    if submission:

        st.divider()

        st.subheader("📍 Accident Location Map")

        accident_map = create_accident_map(
            submission["latitude"],
            submission["longitude"],
            submission["location"]
        )

        st_folium(
            accident_map,
            width=None,
            height=450,
            key="persistent_accident_map"
        )

        st.subheader("Emergency Alert Details")

        result = submission["result"]

        if result["success"]:

            st.success(result["message"])

            if submission["database_saved"]:

                st.success(
                    "Incident saved permanently in SQLite database!"
                )

            else:

                st.warning(
                    "This Incident ID already exists in the database."
                )

            st.json(result["alert"])

        else:

            st.error(result["message"])

        st.warning(
            "DEMO ONLY: No real emergency services have been contacted."
        )


# =====================================
# INCIDENT REPORTS
# =====================================

elif page == "Incident Reports":

    st.subheader("Incident Reports")

    st.write(
        "Search and filter incident records retrieved from the SQLite database."
    )

    records = get_incidents()

    if records:

        reports = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Location",
                "Severity",
                "Status",
                "Created At"
            ]
        )

        st.markdown("### Search and Filter")

        search_col, severity_col, status_col = st.columns([2, 1, 1])

        with search_col:

            search_text = st.text_input(
                "Search Incident ID or Location",
                placeholder="Example: LL04 or Coimbatore"
            )

        with severity_col:

            severity_filter = st.selectbox(
                "Filter by Severity",
                ["All", "Low", "Medium", "High", "Critical"]
            )

        with status_col:

            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Verified", "Pending", "Other"]
            )

        filtered_reports = reports.copy()

        # SEARCH FILTER

        if search_text.strip():

            search_value = search_text.strip()

            matches = (
                filtered_reports["Incident ID"].astype(str).str.contains(
                    search_value, case=False, na=False
                )
                |
                filtered_reports["Location"].astype(str).str.contains(
                    search_value, case=False, na=False
                )
            )

            filtered_reports = filtered_reports[matches]

        # SEVERITY FILTER

        if severity_filter != "All":

            filtered_reports = filtered_reports[
                filtered_reports["Severity"].str.lower()
                == severity_filter.lower()
            ]

        # STATUS FILTER

        if status_filter == "Verified":

            filtered_reports = filtered_reports[
                filtered_reports["Status"].str.contains(
                    "Verified", case=False, na=False
                )
            ]

        elif status_filter == "Pending":

            filtered_reports = filtered_reports[
                filtered_reports["Status"].str.contains(
                    "Pending", case=False, na=False
                )
            ]

        elif status_filter == "Other":

            filtered_reports = filtered_reports[
                ~filtered_reports["Status"].str.contains(
                    "Verified|Pending", case=False, na=False
                )
            ]

        st.divider()

        st.subheader("Filtered Incident Records")

        st.dataframe(
            filtered_reports,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            f"Showing {len(filtered_reports)} of "
            f"{len(reports)} saved incidents."
        )

        # =====================================
        # STEP 19 - CSV EXPORT
        # =====================================

        st.divider()

        st.subheader("Export Incident Reports")

        if not filtered_reports.empty:

            csv_data = filtered_reports.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Download Filtered Reports as CSV",
                data=csv_data,
                file_name="LIFE_LINK_Incident_Reports.csv",
                mime="text/csv",
                key="download_filtered_incidents"
            )

            st.caption(
                f"Exporting {len(filtered_reports)} filtered incident records."
            )

            # =====================================
            # STEP 20 - PDF EXPORT
            # =====================================

            st.divider()

            st.subheader("PDF Report Export")

            try:

                pdf_data = create_pdf_report(
                    filtered_reports,
                    search_text,
                    severity_filter,
                    status_filter
                )

                st.download_button(
                    label="📄 Download Filtered Reports as PDF",
                    data=pdf_data,
                    file_name="LIFE_LINK_Incident_Reports.pdf",
                    mime="application/pdf",
                    key="download_filtered_incidents_pdf"
                )

                st.caption(
                    f"PDF report contains {len(filtered_reports)} "
                    "filtered incident records."
                )

            except ImportError:

                st.error(
                    "ReportLab is not installed. "
                    "Install it using: pip install reportlab"
                )

            except Exception as error:

                st.error(f"PDF generation failed: {error}")

        else:

            st.warning(
                "No incidents match your filters. "
                "There are no records available to export."
            )

    else:

        st.info(
            "No incidents found. "
            "Submit a manually verified incident to create a report."
        )


# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#60758B;">
        LIFE-LINK AI | Academic Prototype |
        Intelligent Emergency Response
    </div>
    """,
    unsafe_allow_html=True
)

st.caption(
    "Last accessed: "
    + datetime.now().strftime("%d-%m-%Y %H:%M")
)
