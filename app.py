import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, time
import calendar
from fpdf import FPDF
from urllib.parse import quote
import webbrowser
import qrcode
from io import BytesIO
import os

# Page Config
st.set_page_config(page_title="C+F | CampusFest Registration & Management", page_icon="💠", layout="wide")

# --- GLOWING CYAN & DARK TEAL CAMPUSFEST THEME ---
st.markdown("""
    <style>
    .stApp {
        background: radial-gradient(circle at 50% 0%, #102a33 0%, #091318 55%, #050a0d 100%);
        color: #e2e8f0;
        font-family: 'Segoe UI', sans-serif;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    .top-banner {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 22px;
        background: rgba(11, 23, 29, 0.85);
        border: 1px solid rgba(0, 242, 254, 0.45);
        border-radius: 14px;
        box-shadow: 0 0 25px rgba(0, 242, 254, 0.15);
        margin-bottom: 18px;
    }
    .brand-title {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: 1px;
        color: #ffffff;
    }
    .brand-accent { color: #00f2fe; }
    .brand-badge {
        border: 1.5px solid #00f2fe;
        color: #00f2fe;
        padding: 4px 12px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 1.1rem;
        box-shadow: 0 0 12px rgba(0, 242, 254, 0.3);
    }
    .neon-card {
        background: rgba(13, 27, 34, 0.78);
        border: 1px solid rgba(0, 242, 254, 0.28);
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 14px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    .pass-card {
        background: linear-gradient(135deg, #0f2933 0%, #09151c 100%);
        border: 2px solid #00f2fe;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 0 25px rgba(0, 242, 254, 0.25);
        color: #ffffff;
    }
    .card-header {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #7dd3fc;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .big-num {
        font-size: 2.1rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
    }
    .growth-pill {
        background: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.4);
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-left: 8px;
    }
    .status-green {
        color: #34d399;
        font-size: 0.78rem;
        font-weight: 700;
        float: right;
    }
    .schedule-pill-active {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid #34d399;
        padding: 2px 10px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 600;
    }
    .schedule-pill-upcoming {
        background: rgba(56, 189, 248, 0.15);
        color: #38bdf8;
        border: 1px solid #38bdf8;
        padding: 2px 10px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 600;
    }
    .branch-pill {
        display: inline-block;
        background: rgba(0, 242, 254, 0.12);
        border: 1px solid rgba(0, 242, 254, 0.35);
        color: #e2e8f0;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.8rem;
        margin: 3px 4px 3px 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(11, 23, 29, 0.7);
        padding: 6px 10px;
        border-radius: 12px;
        border: 1px solid rgba(0, 242, 254, 0.2);
    }
    .stTabs [data-baseweb="tab"] { color: #94a3b8; font-weight: 600; border-radius: 8px; font-size: 0.85rem; }
    .stTabs [aria-selected="true"] {
        background: rgba(0, 242, 254, 0.15) !important;
        color: #00f2fe !important;
        border-bottom: 2px solid #00f2fe !important;
    }
    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #00f2fe 100%);
        color: #041014;
        border: none;
        border-radius: 8px;
        font-weight: 700;
    }
    </style>
""", unsafe_allow_html=True)

# --- INITIALIZE SESSION STATE ---
DATA_FILE = "registrations.csv"
if "reg_df" not in st.session_state:
    if os.path.exists(DATA_FILE):
        df_loaded = pd.read_csv(DATA_FILE)
        if "Phone" not in df_loaded.columns:
            df_loaded["Phone"] = "9876543210"
            df_loaded.to_csv(DATA_FILE, index=False)
        st.session_state.reg_df = df_loaded
    else:
        sample_data = pd.DataFrame([
            {"Name": "Aarav Sharma", "Roll_No": "CS202601", "Branch": "CSE", "Type": "College", "Phone": "9876543210", "Email": "aarav@college.edu", "Status": "Present"},
            {"Name": "Priya Verma", "Roll_No": "IT202614", "Branch": "IT", "Type": "College", "Phone": "9876543211", "Email": "priya@college.edu", "Status": "Present"},
            {"Name": "Rohan Singh", "Roll_No": "EC202609", "Branch": "ECE", "Type": "External", "Phone": "9876543212", "Email": "rohan@college.edu", "Status": "Absent"},
            {"Name": "Ananya Gupta", "Roll_No": "CS202622", "Branch": "CSE", "Type": "College", "Phone": "9876543213", "Email": "ananya@college.edu", "Status": "Present"},
        ])
        sample_data.to_csv(DATA_FILE, index=False)
        st.session_state.reg_df = sample_data

if "event_info" not in st.session_state:
    st.session_state.event_info = {
        "name": "TechInnovate & CampusFest '26",
        "date_obj": date(2026, 12, 30),
        "date": "2026-12-30",
        "time_obj": time(9, 0),
        "time": "09:00 AM",
        "venue": "Main Auditorium, Block A",
        "speaker": "Dept. of Computer Science",
        "capacity": 150
    }

if "upcoming_events" not in st.session_state:
    st.session_state.upcoming_events = [
        {"title": "RoboWars", "time": "11:30 AM", "venue": "Arena B", "date": "2026-12-30", "status": "Upcoming"},
        {"title": "CodeBlitz", "time": "02:00 PM", "venue": "Lab 3", "date": "2026-12-31", "status": "Upcoming"}
    ]

# Helper: Phone & URL Builders
def clean_phone(phone_val):
    digits = "".join(filter(str.isdigit, str(phone_val)))
    if len(digits) == 10:
        return "91" + digits
    return digits if digits else "919999999999"

def make_whatsapp_url(message, phone=""):
    base = "https://whatsapp.com?"
    if phone:
        return f"{base}phone={phone}&text={quote(message)}"
    return f"{base}text={quote(message)}"

def make_gmail_url(subject, body, to_email=""):
    base = "https://google.com"
    if to_email:
        return f"{base}&to={quote(to_email)}&su={quote(subject)}&body={quote(body)}"
    return f"{base}&su={quote(subject)}&body={quote(body)}"

# Helper: Generate QR Code PNG Bytes
def generate_qr_bytes(student, event_info):
    qr_payload = (
        f"PASS-ID: CF26-{student['Roll_No']} | "
        f"Name: {student['Name']} | "
        f"Branch: {student['Branch']} | "
        f"Event: {event_info['name']} ({event_info['date']})"
    )
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(qr_payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#00f2fe", back_color="#09151c")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), qr_payload

# Helper: Generate Styled Participation Certificate PDF (Landscape)
def create_certificate_pdf(student, event_info):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()

    # Outer & Inner Decorative Borders
    pdf.set_draw_color(2, 132, 199)
    pdf.set_line_width(2.5)
    pdf.rect(10, 10, 277, 190)
    pdf.set_draw_color(0, 180, 216)
    pdf.set_line_width(0.8)
    pdf.rect(14, 14, 269, 182)

    # Header Badge
    pdf.set_y(28)
    pdf.set_font("Arial", "B", 13)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(0, 8, "C+F CAMPUSFEST '26  |  JUGAAD ENGINEERS", ln=True, align="C")

    pdf.ln(4)
    pdf.set_font("Arial", "B", 30)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 14, "CERTIFICATE OF PARTICIPATION", ln=True, align="C")

    pdf.ln(6)
    pdf.set_font("Arial", "I", 14)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 8, "This is proudly presented to", ln=True, align="C")

    # Student Name
    pdf.ln(4)
    pdf.set_font("Arial", "B", 26)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(0, 14, f"{student['Name'].upper()}", ln=True, align="C")

    # Student Details
    pdf.set_font("Arial", "", 12)
    pdf.set_text_color(51, 65, 85)
    pdf.cell(0, 8, f"Roll No: {student['Roll_No']}  |  Department: {student['Branch']} ({student.get('Type', 'College')})", ln=True, align="C")

    pdf.ln(6)
    pdf.set_font("Arial", "", 13)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 8, f"for active participation in '{event_info['name']}'", ln=True, align="C")
    pdf.cell(0, 8, f"held on {event_info['date']} at {event_info['venue']}, organized by {event_info['speaker']}.", ln=True, align="C")

    # Signatures Footer
    pdf.set_y(162)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(90, 6, "_________________________", align="C")
    pdf.cell(97, 6, f"Certificate ID: CF26-CERT-{student['Roll_No']}", align="C")
    pdf.cell(90, 6, "_________________________", align="C", ln=True)

    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(90, 6, "Event Coordinator", align="C")
    pdf.cell(97, 6, "Verified Digital Record", align="C")
    pdf.cell(90, 6, "Head of Department", align="C")

    return bytes(pdf.output())

# Helper: Generate Attractive WhatsApp & Email Messages
def generate_smart_messages(student, info, timing_str, btn_label_timing):
    wa_text = (
        f"✨ *OFFICIAL EVENT REMINDER* ✨\n\n"
        f"Hello *{student['Name']}* ({student['Roll_No']})! 👋\n\n"
        f"Get ready! *{info['name']}* is starting *{timing_str}*! 🚀\n\n"
        f"📅 *Date:* {info['date']}\n"
        f"⏰ *Time:* {info['time']}\n"
        f"📍 *Venue:* {info['venue']}\n"
        f"🎟️ *QR Pass ID:* `CF26-{student['Roll_No']}`\n\n"
        f"Please show your QR Pass ID at the gate for instant check-in! 🙌\n"
        f"— *Team C+F CampusFest*"
    )

    email_subject = f"[{btn_label_timing} Reminder] {info['name']} | QR Pass: CF26-{student['Roll_No']}"
    email_body = (
        f"Dear {student['Name']} (Roll No: {student['Roll_No']} | {student['Branch']}),\n\n"
        f"This is a friendly reminder that '{info['name']}', organized by {info['speaker']}, is scheduled to begin {timing_str}.\n\n"
        f"EVENT & QR PASS DETAILS:\n"
        f"----------------------------------------\n"
        f"• QR Pass ID : CF26-{student['Roll_No']}\n"
        f"• Event Name : {info['name']}\n"
        f"• Date       : {info['date']}\n"
        f"• Time       : {info['time']}\n"
        f"• Venue      : {info['venue']}\n"
        f"----------------------------------------\n\n"
        f"Please present your QR Pass ID at the auditorium gate for instant attendance check-in.\n\n"
        f"Warm Regards,\nC+F Organizing Team"
    )
    return wa_text, email_subject, email_body

# Helper: Dynamic HTML Calendar
def build_dynamic_calendar(selected_date, upcoming_list):
    year = selected_date.year
    month = selected_date.month
    month_name = selected_date.strftime("%b %Y")
    cal = calendar.monthcalendar(year, month)

    upcoming_days = {
        int(ev["date"].split("-")[2])
        for ev in upcoming_list
        if ev["date"].startswith(f"{year}-{month:02d}")
    }

    html = f'<div class="neon-card"><div class="card-header">Event Schedule Calendar <span style="float:right; color:#00f2fe;">{month_name}</span></div>'
    html += '<table style="width:100%; text-align:center; font-size:0.78rem; color:#cbd5e1; border-collapse:separate; border-spacing:3px;">'
    html += '<tr style="color:#64748b;"><th>M</th><th>T</th><th>W</th><th>T</th><th>F</th><th>S</th><th>S</th></tr>'

    for week in cal:
        html += "<tr>"
        for day in week:
            if day == 0:
                html += "<td></td>"
            elif day == selected_date.day:
                html += f'<td style="background:#00f2fe; color:#041014; border-radius:6px; font-weight:800; padding:3px;">{day}</td>'
            elif day in upcoming_days:
                html += f'<td style="border:1px solid #00f2fe; color:#00f2fe; border-radius:6px; font-weight:700; padding:3px;">{day}</td>'
            else:
                html += f'<td style="padding:3px;">{day}</td>'
        html += "</tr>"
    html += "</table></div>"
    return html

# Helper: Generate Attendance PDF
def create_attendance_pdf(df, event_info):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "CAMPUS EVENT ATTENDANCE REPORT", ln=True, align="C")
    
    pdf.set_font("Arial", "", 11)
    pdf.ln(4)
    pdf.cell(0, 7, f"Event Name: {event_info['name']}", ln=True)
    pdf.cell(0, 7, f"Date & Time: {event_info['date']} at {event_info['time']}", ln=True)
    pdf.cell(0, 7, f"Venue: {event_info['venue']} | Organizer: {event_info['speaker']}", ln=True)
    
    total = len(df)
    present = len(df[df["Status"] == "Present"])
    absent = len(df[df["Status"] == "Absent"])
    pdf.cell(0, 7, f"Total Registered: {total} | Present: {present} | Absent: {absent}", ln=True)
    pdf.ln(6)

    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(200, 230, 240)
    col_widths = [12, 48, 32, 22, 52, 24]
    headers = ["No.", "Student Name", "Roll No", "Branch", "Email", "Status"]
    for h, w in zip(headers, col_widths):
        pdf.cell(w, 8, h, border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Arial", "", 9)
    for idx, row in df.iterrows():
        pdf.cell(col_widths[0], 8, str(idx + 1), border=1, align="C")
        pdf.cell(col_widths[1], 8, str(row["Name"])[:24], border=1)
        pdf.cell(col_widths[2], 8, str(row["Roll_No"]), border=1, align="C")
        pdf.cell(col_widths[3], 8, str(row["Branch"]), border=1, align="C")
        pdf.cell(col_widths[4], 8, str(row["Email"])[:28], border=1)
        pdf.cell(col_widths[5], 8, str(row["Status"]), border=1, align="C")
        pdf.ln()

    return bytes(pdf.output())

# --- TOP HEADER BANNER ---
current_ev_title = st.session_state.event_info["name"].upper()
st.markdown(f"""
    <div class="top-banner">
        <div>
            <div style="color:#00f2fe; font-size:0.85rem; font-weight:700; letter-spacing:1.5px;">{current_ev_title}</div>
            <div class="brand-title">REGISTRATION & <span class="brand-accent">MANAGEMENT</span></div>
        </div>
        <div class="brand-badge">C+F</div>
    </div>
""", unsafe_allow_html=True)

# --- NAVIGATION TABS (6 TABS INCLUDING QR PASSES & CERTIFICATES) ---
tab_dash, tab_event, tab_reg, tab_rem, tab_rep, tab_qr_cert = st.tabs([
    "💠 DASHBOARD",
    "📢 EVENTS",
    "📝 REGISTRATIONS",
    "⏰ REMINDERS",
    "📊 ATTENDANCE",
    "🎟️ QR PASSES & CERTIFICATES"
])

# =========================================================
# TAB 1: COMMAND CENTER DASHBOARD
# =========================================================
with tab_dash:
    df = st.session_state.reg_df
    info = st.session_state.event_info
    total_reg = len(df)
    college_count = len(df[df["Type"] == "College"]) if "Type" in df.columns else total_reg
    external_count = len(df[df["Type"] == "External"]) if "Type" in df.columns else 0
    present_count = len(df[df["Status"] == "Present"])
    absent_count = len(df[df["Status"] == "Absent"])
    pending_count = len(df[df["Status"] == "Registered"])
    turnout_pct = int((present_count / total_reg) * 100) if total_reg > 0 else 0
    cap_pct = min(int((total_reg / info["capacity"]) * 100), 100) if info["capacity"] > 0 else 0

    col_left, col_mid, col_right = st.columns([1.15, 1.3, 1.15])

    with col_left:
        st.markdown(f"""
            <div class="neon-card">
                <div class="card-header">Registration Summary</div>
                <div style="color:#94a3b8; font-size:0.82rem;">Total Registrations</div>
                <div>
                    <span class="big-num">{total_reg}</span>
                    <span class="growth-pill">{cap_pct}% Full</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        trend_x = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        trend_y = [1, 2, 2, 3, 4, 5, max(1, total_reg)]
        fig_wave = go.Figure()
        fig_wave.add_trace(go.Scatter(
            x=trend_x, y=trend_y, mode="lines+markers",
            line=dict(color="#00f2fe", width=3, shape="spline"),
            marker=dict(size=7, color="#ffffff", line=dict(color="#00f2fe", width=2)),
            fill="tozeroy", fillcolor="rgba(0, 242, 254, 0.14)"
        ))
        fig_wave.update_layout(
            height=155, margin=dict(l=5, r=5, t=10, b=5),
            paper_bgcolor="rgba(13, 27, 34, 0.78)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False, color="#64748b", tickfont=dict(size=10)),
            yaxis=dict(showgrid=False, showticklabels=False), showlegend=False
        )
        st.plotly_chart(fig_wave, use_container_width=True)

        st.markdown(f"""
            <div class="neon-card" style="padding:12px 16px;">
                <div style="color:#94a3b8; font-size:0.8rem;">🎓 College Participants</div>
                <div style="font-size:1.35rem; font-weight:700; color:#fff;">{college_count}</div>
            </div>
            <div class="neon-card" style="padding:12px 16px;">
                <div style="color:#94a3b8; font-size:0.8rem;">🌐 External Participants</div>
                <div style="font-size:1.35rem; font-weight:700; color:#fff;">{external_count}</div>
            </div>
            <div class="neon-card" style="padding:12px 16px;">
                <div style="color:#94a3b8; font-size:0.8rem;">✅ Verified Check-Ins (Present)</div>
                <div style="font-size:1.35rem; font-weight:700; color:#00f2fe;">{present_count}</div>
            </div>
        """, unsafe_allow_html=True)

    with col_mid:
        st.markdown('<div class="card-header" style="padding-left:4px;">Live Event & Attendance Overview</div>', unsafe_allow_html=True)
        
        st.markdown(f"""
            <div class="neon-card">
                <div style="font-size:0.75rem; color:#7dd3fc; font-weight:700;">MAIN EVENT • {info['date']} <span class="status-green">● Active</span></div>
                <div style="font-size:1.05rem; font-weight:700; margin:6px 0;">🚀 {info['name']}</div>
                <div style="display:flex; justify-content:space-between; font-size:0.85rem; color:#cbd5e1; margin-bottom:8px;">
                    <span><b style="color:#00f2fe; font-size:1.1rem;">{total_reg}</b> Registered</span>
                    <span><b style="color:#fff; font-size:1.1rem;">{info['capacity']}</b> Max Seats</span>
                </div>
                <div style="background:#1e293b; height:6px; border-radius:4px;">
                    <div style="background:linear-gradient(90deg,#0284c7,#00f2fe); width:{cap_pct}%; height:6px; border-radius:4px;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
            <div class="neon-card">
                <div style="font-size:0.75rem; color:#7dd3fc; font-weight:700;">ATTENDANCE & CHECK-IN <span class="status-green">● {turnout_pct}% Turnout</span></div>
                <div style="font-size:1.05rem; font-weight:700; margin:6px 0;">✅ Live Participant Turnout</div>
                <div style="display:flex; justify-content:space-between; font-size:0.85rem; color:#cbd5e1; margin-bottom:8px;">
                    <span><b style="color:#34d399; font-size:1.1rem;">{present_count}</b> Present</span>
                    <span><b style="color:#f87171; font-size:1.1rem;">{absent_count}</b> Absent</span>
                    <span><b style="color:#fbbf24; font-size:1.1rem;">{pending_count}</b> Pending</span>
                </div>
                <div style="background:#1e293b; height:6px; border-radius:4px;">
                    <div style="background:linear-gradient(90deg,#10b981,#00f2fe); width:{turnout_pct}%; height:6px; border-radius:4px;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if not df.empty and "Branch" in df.columns:
            branch_counts = df["Branch"].value_counts()
            pills_html = "".join([
                f'<span class="branch-pill"><b style="color:#00f2fe;">{b}:</b> {c}</span>'
                for b, c in branch_counts.items()
            ])
            top_branch = branch_counts.index[0]
        else:
            pills_html = '<span style="color:#94a3b8; font-size:0.82rem;">No registrations yet</span>'
            top_branch = "N/A"

        st.markdown(f"""
            <div class="neon-card">
                <div style="font-size:0.75rem; color:#7dd3fc; font-weight:700;">DEPARTMENT BREAKDOWN <span class="status-green">● Top: {top_branch}</span></div>
                <div style="font-size:1.05rem; font-weight:700; margin:6px 0;">🏫 Branch-wise Registrations</div>
                <div style="margin-top:8px;">{pills_html}</div>
            </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown(build_dynamic_calendar(info["date_obj"], st.session_state.upcoming_events), unsafe_allow_html=True)

        items_html = f'<div style="display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid rgba(148,163,184,0.12);"><div><div style="font-weight:700; font-size:0.9rem; color:#00f2fe;">💻 {info["name"]}</div><div style="font-size:0.75rem; color:#94a3b8;">{info["date"]} • {info["time"]} • {info["venue"]}</div></div><span class="schedule-pill-active">Main Event</span></div>'

        for ev in st.session_state.upcoming_events:
            items_html += f'<div style="display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid rgba(148,163,184,0.12);"><div><div style="font-weight:700; font-size:0.88rem; color:#f8fafc;">⚡ {ev["title"]}</div><div style="font-size:0.75rem; color:#94a3b8;">{ev["date"]} • {ev["time"]} • {ev["venue"]}</div></div><span class="schedule-pill-upcoming">Upcoming</span></div>'

        st.markdown(f'<div class="neon-card"><div class="card-header">Event Schedule & Upcoming</div>{items_html}</div>', unsafe_allow_html=True)

# =========================================================
# TAB 2: EVENTS & ANNOUNCEMENT GENERATOR
# =========================================================
with tab_event:
    st.subheader("📢 Configure Main Event & Auto-Generate Announcements")
    c1, c2 = st.columns(2)
    with c1:
        ev_name = st.text_input("Main Event Title", value=st.session_state.event_info["name"])
        ev_date = st.date_input("Main Event Date", value=st.session_state.event_info["date_obj"])
        ev_time = st.time_input("Start Time", value=st.session_state.event_info["time_obj"])
    with c2:
        ev_venue = st.text_input("Venue", value=st.session_state.event_info["venue"])
        ev_speaker = st.text_input("Host / Department", value=st.session_state.event_info["speaker"])
        ev_cap = st.number_input("Max Capacity", min_value=10, value=st.session_state.event_info["capacity"], step=10)

    if st.button("✅ Update Main Event on Dashboard"):
        st.session_state.event_info = {
            "name": ev_name,
            "date_obj": ev_date,
            "date": str(ev_date),
            "time_obj": ev_time,
            "time": ev_time.strftime("%I:%M %p"),
            "venue": ev_venue,
            "speaker": ev_speaker,
            "capacity": ev_cap
        }
        st.success("Dashboard Title, Calendar & Schedule updated!")
        st.rerun()

    st.divider()
    st.subheader("🗓️ Manage Upcoming Events (Add or Delete)")
    u1, u2 = st.columns([1, 2])
    with u1:
        with st.form("upcoming_form", clear_on_submit=True):
            up_title = st.text_input("Upcoming Event Name", placeholder="e.g., AI Workshop")
            up_date = st.date_input("Date", value=ev_date)
            up_time = st.time_input("Time", value=time(14, 0))
            up_venue = st.text_input("Venue", placeholder="e.g., Seminar Hall 2")
            if st.form_submit_button("➕ Add to Upcoming Events"):
                if up_title:
                    st.session_state.upcoming_events.append({
                        "title": up_title,
                        "date": str(up_date),
                        "time": up_time.strftime("%I:%M %p"),
                        "venue": up_venue or "Campus Venue",
                        "status": "Upcoming"
                    })
                    st.success(f"Added '{up_title}' to Dashboard!")
                    st.rerun()
    with u2:
        st.markdown("**Current Upcoming Events List:**")
        if st.session_state.upcoming_events:
            st.dataframe(pd.DataFrame(st.session_state.upcoming_events), use_container_width=True, hide_index=True)
            del_ev_options = [f"{i+1}. {e['title']} ({e['date']})" for i, e in enumerate(st.session_state.upcoming_events)]
            selected_del_ev = st.selectbox("Select Upcoming Event to Remove", del_ev_options)
            if st.button("🗑️ Delete Selected Event"):
                del_idx = del_ev_options.index(selected_del_ev)
                removed_ev = st.session_state.upcoming_events.pop(del_idx)
                st.warning(f"Deleted upcoming event: {removed_ev['title']}")
                st.rerun()
        else:
            st.info("No upcoming events scheduled yet.")

    st.divider()
    a1, a2 = st.columns(2)
    with a1:
        st.markdown("**📱 Auto-Generated WhatsApp Group Post**")
        wa_post = (
            f"🚀 *BIG CAMPUS ANNOUNCEMENT!* 🚀\n\n"
            f"Join us for *{ev_name}* hosted by *{ev_speaker}*! ✨\n\n"
            f"📅 *Date:* {ev_date}\n"
            f"⏰ *Time:* {ev_time.strftime('%I:%M %p')}\n"
            f"📍 *Venue:* {ev_venue}\n"
            f"🎟️ *Seats:* Only {ev_cap} slots available!\n\n"
            f"Register now before seats fill up! 🙌"
        )
        edited_wa_post = st.text_area("Social Caption (Editable)", value=wa_post, height=180)
        if st.button("💬 Launch WhatsApp Web for Group", key="btn_wa_ann"):
            webbrowser.open(make_whatsapp_url(edited_wa_post))
            st.success("✅ Opening WhatsApp Web! Select your group and press Enter.")
        with st.expander("📋 One-Click Copy Text"):
            st.code(edited_wa_post, language=None)

    with a2:
        st.markdown("**📧 Auto-Generated Official Email Notice**")
        em_post = (
            f"Dear Students,\n\n"
            f"We are delighted to invite you to '{ev_name}', organized by {ev_speaker}. "
            f"The event will be held on {ev_date} at {ev_time.strftime('%I:%M %p')} in {ev_venue}.\n\n"
            f"Seats are limited to {ev_cap} participants. Please complete your registration at the earliest.\n\n"
            f"Best Regards,\nC+F Organizing Team"
        )
        edited_em_post = st.text_area("Email Draft (Editable)", value=em_post, height=180)
        if st.button("📧 Launch Gmail Web for Announcement", key="btn_em_ann"):
            webbrowser.open(make_gmail_url(f"Invitation: {ev_name}", edited_em_post))
            st.success("✅ Opening Gmail Compose in your browser!")

# =========================================================
# TAB 3: STUDENT REGISTRATIONS
# =========================================================
with tab_reg:
    r1, r2 = st.columns([1, 2])
    with r1:
        st.subheader("➕ Register Participant")
        with st.form("reg_form", clear_on_submit=True):
            s_name = st.text_input("Full Name")
            s_roll = st.text_input("Roll Number")
            s_branch = st.selectbox("Branch", ["CSE", "IT", "ECE", "ME", "Civil", "MBA"])
            s_type = st.selectbox("Participant Type", ["College", "External"])
            s_phone = st.text_input("WhatsApp Number (10 digits)", placeholder="e.g., 9876543210")
            s_email = st.text_input("Email Address")
            if st.form_submit_button("Add Registration"):
                if s_name and s_roll:
                    new_row = pd.DataFrame([{
                        "Name": s_name, "Roll_No": s_roll.upper(), "Branch": s_branch,
                        "Type": s_type, "Phone": s_phone or "9876543210",
                        "Email": s_email, "Status": "Registered"
                    }])
                    st.session_state.reg_df = pd.concat([st.session_state.reg_df, new_row], ignore_index=True)
                    st.session_state.reg_df.to_csv(DATA_FILE, index=False)
                    st.success(f"✅ {s_name} registered! QR Pass generated in Tab 6.")
                    st.rerun()
    with r2:
        st.subheader("📋 Registered Students Directory")
        st.dataframe(st.session_state.reg_df, use_container_width=True, hide_index=True)

        if not st.session_state.reg_df.empty:
            st.markdown("---")
            del_st_options = [
                f"#{i+1} - {row['Name']} ({row['Roll_No']})"
                for i, row in st.session_state.reg_df.iterrows()
            ]
            selected_del_st = st.selectbox("🗑️ Select Wrong Entry to Delete", del_st_options)
            if st.button("🗑️ Delete Selected Student"):
                st_idx = del_st_options.index(selected_del_st)
                removed_name = st.session_state.reg_df.iloc[st_idx]["Name"]
                st.session_state.reg_df = st.session_state.reg_df.drop(st.session_state.reg_df.index[st_idx]).reset_index(drop=True)
                st.session_state.reg_df.to_csv(DATA_FILE, index=False)
                st.warning(f"Deleted registration: {removed_name}")
                st.rerun()

# =========================================================
# TAB 4: SMART REMINDERS & AUTO-OPEN WHATSAPP / GMAIL
# =========================================================
with tab_rem:
    info = st.session_state.event_info
    st.subheader(f"🚀 Smart Auto-Message & Direct Dispatch — {info['name']}")
    rem_timing = st.radio("Select Reminder Timing", ["24 Hours Before Event", "1 Hour Before Event"], horizontal=True)
    
    is_24hr = "24 Hours" in rem_timing
    timing_str = "in 24 hours (tomorrow)" if is_24hr else "in 1 hour"
    btn_label_timing = "24-Hour" if is_24hr else "1-Hour"

    if not st.session_state.reg_df.empty:
        options = [f"#{i+1} - {r['Name']} ({r['Roll_No']})" for i, r in st.session_state.reg_df.iterrows()]
        chosen = st.selectbox("🎯 Select Student (or send to WhatsApp Group below)", options, index=min(2, len(options)-1))
        idx = options.index(chosen)
        student = st.session_state.reg_df.iloc[idx]

        wa_msg, em_subj, em_body = generate_smart_messages(student, info, timing_str, btn_label_timing)
        wa_phone = clean_phone(student.get("Phone", ""))

        p_col1, p_col2 = st.columns(2)
        with p_col1:
            st.markdown("**💬 Auto-Generated WhatsApp Message**")
            edited_wa = st.text_area("WhatsApp Preview (Editable)", value=wa_msg, height=210)
            
            b_wa1, b_wa2 = st.columns(2)
            with b_wa1:
                if st.button("👥 Send to WhatsApp Group", use_container_width=True):
                    webbrowser.open(make_whatsapp_url(edited_wa))
                    st.success("✅ WhatsApp Web opened! Select your group to send.")
            with b_wa2:
                if st.button(f"🟢 Send to {student['Name']}", use_container_width=True):
                    webbrowser.open(make_whatsapp_url(edited_wa, wa_phone))
                    st.success(f"✅ Opening chat with {student['Name']} on WhatsApp Web!")
            with st.expander("📋 One-Click Copy WhatsApp Message"):
                st.code(edited_wa, language=None)

        with p_col2:
            st.markdown(f"**📧 Auto-Generated Email ({student['Email']})**")
            edited_em = st.text_area("Email Preview (Editable)", value=em_body, height=210)
            if st.button(f"🔴 Open in Gmail & Send to {student['Name']}", use_container_width=True):
                webbrowser.open(make_gmail_url(em_subj, edited_em, str(student['Email'])))
                st.success(f"✅ Gmail Compose opened for {student['Name']}!")

# =========================================================
# TAB 5: ATTENDANCE & PDF REPORT EXPORT
# =========================================================
with tab_rep:
    st.subheader("📊 Live Attendance Check-In & PDF Report")
    edited = st.data_editor(
        st.session_state.reg_df,
        column_config={"Status": st.column_config.SelectboxColumn("Status", options=["Present", "Absent", "Registered"])},
        use_container_width=True,
        hide_index=True,
        key="attendance_editor"
    )

    if not edited.equals(st.session_state.reg_df):
        st.session_state.reg_df = edited.copy()
        edited.to_csv(DATA_FILE, index=False)
        st.rerun()

    btn_c1, btn_c2 = st.columns(2)
    with btn_c1:
        if st.button("💾 Save & Sync Attendance"):
            st.session_state.reg_df = edited.copy()
            edited.to_csv(DATA_FILE, index=False)
            st.success("✅ Attendance saved & synced to Dashboard!")
            st.rerun()

    with btn_c2:
        pdf_bytes = create_attendance_pdf(edited, st.session_state.event_info)
        st.download_button(
            label="📄 Download Attendance Report (PDF)",
            data=pdf_bytes,
            file_name="Campus_Event_Attendance_Report.pdf",
            mime="application/pdf"
        )

    branch_df = edited.groupby(["Branch", "Status"]).size().reset_index(name="Count")
    fig_b = px.bar(branch_df, x="Branch", y="Count", color="Status", barmode="group", color_discrete_sequence=["#00f2fe", "#0284c7", "#34d399"])
    fig_b.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"))
    st.plotly_chart(fig_b, use_container_width=True)

# =========================================================
# TAB 6: QR-CODE EVENT PASSES & AUTOMATIC CERTIFICATES
# =========================================================
with tab_qr_cert:
    info = st.session_state.event_info
    df = st.session_state.reg_df

    qr_col, cert_col = st.columns(2)

    # --- LEFT SIDE: QR-CODE EVENT PASS + GATE CHECK-IN ---
    with qr_col:
        st.subheader("🎟️ QR-Code Event Pass & Gate Check-In")
        if not df.empty:
            pass_options = [f"#{i+1} - {r['Name']} ({r['Roll_No']})" for i, r in df.iterrows()]
            selected_pass = st.selectbox("Select Student for Event Pass", pass_options, key="qr_select")
            p_idx = pass_options.index(selected_pass)
            p_student = df.iloc[p_idx]

            qr_png, qr_text = generate_qr_bytes(p_student, info)

            st.markdown(f"""
                <div class="pass-card">
                    <div style="color:#00f2fe; font-size:0.78rem; font-weight:700; letter-spacing:1.2px;">OFFICIAL VIP EVENT PASS</div>
                    <div style="font-size:1.35rem; font-weight:800; margin:4px 0;">{p_student['Name']}</div>
                    <div style="font-size:0.85rem; color:#94a3b8;">Roll No: <b style="color:#fff;">{p_student['Roll_No']}</b> • Branch: <b style="color:#fff;">{p_student['Branch']}</b></div>
                    <div style="font-size:0.82rem; color:#7dd3fc; margin-top:6px;">Event: {info['name']} | {info['date']} ({info['time']})</div>
                    <div style="font-size:0.8rem; color:#34d399; margin-top:4px;">Pass ID: <b>CF26-{p_student['Roll_No']}</b> • Status: <b>{p_student['Status']}</b></div>
                </div>
            """, unsafe_allow_html=True)

            st.write("")
            q_img_col, q_btn_col = st.columns([1, 1.3])
            with q_img_col:
                st.image(qr_png, caption=f"CF26-{p_student['Roll_No']}", width=165)
            with q_btn_col:
                st.download_button(
                    label="📥 Download QR Pass (PNG)",
                    data=qr_png,
                    file_name=f"QR_Pass_{p_student['Roll_No']}.png",
                    mime="image/png",
                    use_container_width=True
                )
                if st.button(f"📲 Send Pass Info on WhatsApp", use_container_width=True):
                    pass_msg = f"🎟️ *YOUR EVENT QR PASS*\n\nName: *{p_student['Name']}*\nPass ID: *CF26-{p_student['Roll_No']}*\nEvent: *{info['name']}*\nDate: {info['date']} at {info['time']}\nVenue: {info['venue']}\n\nShow this Pass ID at the gate for instant check-in!"
                    webbrowser.open(make_whatsapp_url(pass_msg, clean_phone(p_student.get("Phone", ""))))

            st.divider()
            st.markdown("**🔍 Gate QR Scanner / Instant Check-In**")
            scan_input = st.text_input("Enter Roll No or Scanned Pass ID (e.g., EC202609 or CF26-EC202609)", placeholder="Scan or type Roll No...")
            if st.button("✅ Verify Pass & Mark Present"):
                clean_code = scan_input.strip().upper().replace("CF26-", "")
                match_mask = st.session_state.reg_df["Roll_No"].str.upper() == clean_code
                if match_mask.any():
                    st.session_state.reg_df.loc[match_mask, "Status"] = "Present"
                    st.session_state.reg_df.to_csv(DATA_FILE, index=False)
                    matched_name = st.session_state.reg_df.loc[match_mask, "Name"].values[0]
                    st.success(f"🎉 Check-In Verified! **{matched_name}** marked as **Present** & synced to Dashboard!")
                    st.rerun()
                else:
                    st.error("❌ Invalid Pass ID / Roll Number not found!")

    # --- RIGHT SIDE: AUTOMATIC PARTICIPATION CERTIFICATES ---
    with cert_col:
        st.subheader("🏆 Automatic Participation Certificates")
        present_df = df[df["Status"] == "Present"]

        if not present_df.empty:
            st.success(f"✅ **{len(present_df)} Verified Attendees** are eligible for automatic certificates.")
            cert_options = [f"{r['Name']} ({r['Roll_No']})" for _, r in present_df.iterrows()]
            selected_cert = st.selectbox("Select Verified Attendee", cert_options, key="cert_select")
            c_idx = cert_options.index(selected_cert)
            c_student = present_df.iloc[c_idx]

            cert_pdf = create_certificate_pdf(c_student, info)

            st.markdown(f"""
                <div class="neon-card" style="border-color:#34d399;">
                    <div style="color:#34d399; font-size:0.78rem; font-weight:700;">CERTIFICATE READY TO ISSUE</div>
                    <div style="font-size:1.25rem; font-weight:800; margin:4px 0;">🎓 {c_student['Name']}</div>
                    <div style="font-size:0.85rem; color:#cbd5e1;">Roll No: {c_student['Roll_No']} • Branch: {c_student['Branch']}</div>
                    <div style="font-size:0.8rem; color:#94a3b8; margin-top:6px;">Certificate ID: <b>CF26-CERT-{c_student['Roll_No']}</b></div>
                </div>
            """, unsafe_allow_html=True)

            c_b1, c_b2 = st.columns(2)
            with c_b1:
                st.download_button(
                    label="📄 Download Certificate (PDF)",
                    data=cert_pdf,
                    file_name=f"Certificate_{c_student['Roll_No']}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            with c_b2:
                if st.button(f"📧 Email Certificate Notice", use_container_width=True):
                    c_subj = f"Congratulations! Participation Certificate - {info['name']}"
                    c_body = (
                        f"Dear {c_student['Name']} ({c_student['Roll_No']}),\n\n"
                        f"Thank you for attending '{info['name']}' on {info['date']}.\n"
                        f"Your Official Participation Certificate (ID: CF26-CERT-{c_student['Roll_No']}) has been generated.\n\n"
                        f"Best Regards,\nTeam C+F CampusFest"
                    )
                    webbrowser.open(make_gmail_url(c_subj, c_body, str(c_student["Email"])))
                    st.success(f"✅ Gmail opened for {c_student['Name']}!")

            st.divider()
            st.markdown("**📋 All Eligible Attendees (Present Students)**")
            st.dataframe(
                present_df[["Name", "Roll_No", "Branch", "Email", "Status"]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("⚠️ No students are marked 'Present' yet. Check in a student via QR Pass or Tab 5 to unlock certificates!")
