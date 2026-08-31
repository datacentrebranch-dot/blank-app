import os
import sqlite3
import base64
import pandas as pd
from datetime import datetime
import streamlit as st

# 1. Page Config
st.set_page_config(
    page_title="Family Welfare System - Traffic Police Punjab",
    page_icon="🛡️",
    layout="wide"
)

# 2. Custom CSS Styling
st.markdown("""
    <style>
        .main { background-color: #f8f9fa; }
        
        [data-testid="stSidebar"] > div:first-child {
            display: flex;
            flex-direction: column;
            height: 100vh;
        }
        [data-testid="stSidebar"] { background-color: #0b192c; }
        [data-testid="stSidebar"] * { color: #ffffff !important; }
        
        [data-testid="stSidebar"] div.stButton > button {
            background-color: #162a45 !important;
            color: #ffffff !important;
            border: 1px solid #2e7d32 !important;
            width: 100% !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
        }
        [data-testid="stSidebar"] div.stButton > button:hover {
            background-color: #2e7d32 !important;
            color: #ffffff !important;
        }
        
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border-left: 5px solid #2e7d32;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        
        .header-container {
            background-color: #ffffff;
            padding: 25px 20px;
            border-radius: 10px;
            text-align: center;
            border-bottom: 4px solid #2e7d32;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            margin-bottom: 25px;
        }
        .main-title {
            color: #0b192c;
            font-size: 2.3rem;
            font-weight: 800;
            letter-spacing: 1px;
            margin: 0;
            text-transform: uppercase;
        }
        .dept-title {
            color: #2e7d32;
            font-size: 1.4rem;
            font-weight: 700;
            margin-top: 5px;
            margin-bottom: 8px;
        }
        .tagline-text {
            color: #555555;
            font-size: 1rem;
            font-style: italic;
        }
        .stForm {
            background-color: #ffffff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }
        div.stFormSubmitButton > button {
            background-color: #0b192c !important;
            color: #ffffff !important;
            border: none !important;
            font-weight: 600 !important;
            padding: 10px 24px !important;
            border-radius: 6px !important;
            width: 100% !important;
        }
        div.stFormSubmitButton > button:hover {
            background-color: #2e7d32 !important;
            color: #ffffff !important;
        }
    </style>
""", unsafe_allow_html=True)

# Helper function to get base64 image strings
def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return None

# Database Connection Helper
DB_FILE = "welfare_system.db"

def get_connection():
    return sqlite3.connect(DB_FILE)

# 3. Database Initialization Function
def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS members (
            belt_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            father_name TEXT,
            cnic TEXT,
            mobile TEXT,
            join_date DATE
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            belt_no TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_date DATE NOT NULL,
            month_year TEXT NOT NULL,
            FOREIGN KEY (belt_no) REFERENCES members (belt_no)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, password, full_name, role, status) VALUES (?, ?, ?, ?, ?)",
            ("admin", "admin123", "System Administrator", "Admin", "Active")
        )

    initial_members = [
        ("2751", "Fazal Ur Rehman"), ("2758", "Aas Muhammad"), ("2763", "Umar"),
        ("2768", "Tanveer Ahmad"), ("2771", "Salman Khan"), ("2783", "Ashraf"),
        ("2792", "Ramzan Gujar"), ("2793", "Irfan"), ("2799", "Jarrar Hussain"),
        ("2803", "Imran"), ("2808", "Shahbaz"), ("2809", "Shahzad"),
        ("2822", "Usman Sheikh"), ("2826", "Moshin"), ("2832", "Imtiaz"),
        ("2839", "Abid"), ("2847", "Shafique"), ("2850", "Aaoun Shah"),
        ("2854", "Matloob Elahi"), ("2855", "Waheed"), ("2956", "M Javed"),
        ("2858", "Naveed"), ("2861", "Soban Shabbir"), ("2867", "Husnain Raza"),
        ("2868", "Kamran"), ("2873", "Naeem"), ("2874", "Ahad Rasheed"),
        ("2875", "Awais Butt"), ("2880", "Tanveer"), ("2882", "Yasin"),
        ("2888", "Malik Mohsin"), ("2894", "Irfan Ul Haq"), ("2898", "Soban Shabbir"),
        ("2902", "Khobaib"), ("2906", "Mohsin"), ("2907", "Ali Hassan"),
        ("2915", "Afzal"), ("2932", "Abdul Rauf"), ("2933", "Zaheer"),
        ("2936", "Azhar Ayub"), ("2940", "Naveed"), ("2946", "Ghulam Dastgir"),
        ("2956-2", "Javaid Saddique"), ("2958", "Hafiz Usman"), ("2959", "Kasif"),
        ("2960", "Amir Kamal"), ("2966", "Sajjad"), ("2967", "Husnain"),
        ("2970", "Yasin"), ("2983", "Farooq"), ("2984", "Irfan"),
        ("2986", "Abdul Ghafor"), ("2987", "Khwaja Babar"), ("3007", "Asif"),
        ("3008", "Naeem"), ("3010", "Khzir"), ("3012", "Shahzad"),
        ("3013", "Saeed"), ("3018", "Waseem Bhatti"), ("3021", "Afzal"),
        ("3023", "Farooq"), ("3024", "Farooq"), ("3030", "Asif"),
        ("3038", "Qaisar"), ("3042", "Umer"), ("3044", "Ikram Bhullar"),
        ("3046", "Shabaz"), ("3048", "Akhlaq"), ("3049", "Irfan Shah"),
        ("3050", "Ahmer"), ("3059", "Abdul Wahid"), ("3061", "Mohadis"),
        ("3065", "Naveed Anwar"), ("3078", "Wazir"), ("3085", "Rai Ishaq"),
        ("3090", "Umer Jamil"), ("3091", "M. Ali"), ("3101", "Zulfigar"),
        ("3105", "Mohsin Umair"), ("3107", "Ansar"), ("3110", "Talat Aziz"),
        ("3115", "Hamid"), ("3125", "Mashad"), ("3127", "Irfan"),
        ("3137", "Nabeel"), ("3140", "Usman Altaf"), ("3145", "Faisal"),
        ("3153", "Rana Tariq"), ("3155", "Ijaz"), ("3161", "Rai Imran"),
        ("3163", "Khurram Raza"), ("3164", "Tariq"), ("3170", "Farooq"),
        ("3185", "Noor Hassan"), ("3188", "Mzmal"), ("3191", "Shakeel"),
        ("3195", "Pervaiz"), ("3198", "Imran"), ("3204", "Agha Adnan"),
        ("3206", "Rashid"), ("3209", "Qamar"), ("3214", "Junaid Butt 3214"),
        ("3218", "Faisal"), ("3220", "Ghazi Noor"), ("3232", "Afzal"),
        ("3233", "Khizer"), ("3251", "Adnan Abid 3251"), ("3257", "Muhammad Kashif 3257"),
        ("3258", "Farooq"), ("3268", "Mehmood Hassan"), ("3269", "Zubair"),
        ("3277", "Abid"), ("3285", "Hafiz Farhan 3285"), ("3287", "Shaikh Adeel 3287"),
        ("3290", "Irfan"), ("3296", "Adil"), ("3304", "Nasir"),
        ("3308", "Sajjad"), ("3313", "Rizwan"), ("3319", "Irfan Bashir 3319"),
        ("3322", "Kashif"), ("3323", "Ahmed"), ("3326", "Rana Noroz Abid 3326"),
        ("3327", "Muhammad Tahir 3327"), ("3329", "Akram Shahzad 3329"), ("3331", "Shahid"),
        ("3332", "Adnan"), ("3333", "Main Asif Wagi"), ("3336", "Sarfraz Shah"),
        ("3337", "Hasan"), ("3342", "Umair Butt"), ("3344", "Husnain"),
        ("3345", "Naeem"), ("3346", "Ghulam Rabbani 3346"), ("3349", "Mohsin"),
        ("3352", "Hasan"), ("3353", "Mirza Zaheer"), ("3356", "Fakhar"),
        ("3357", "Ashfaq"), ("3359", "Safdar"), ("3360", "Mazhar"),
        ("3361", "Shahid"), ("3365", "Hanif 3365"), ("3366", "Babar Khatak"),
        ("3379", "M Hussain"), ("3380", "Rehan"), ("3382", "Shahzada Adnan"),
        ("3383", "Fahad"), ("3386", "Ali Raza Baig"), ("3387", "Rehman Gujjar"),
        ("3388", "Ahsan"), ("3390", "Husnain"), ("3392", "Asif"),
        ("3395", "Shahid"), ("3397", "Adnan Butt"), ("3400", "Sohail Iqbal"),
        ("3402", "Syed Usman"), ("3412", "Syed Nabeel"), ("3415", "Umar Farooq"),
        ("3416", "Kashif"), ("STW-1", "Gulam Mustafa"), ("STW-2", "Waseem"),
        ("2241", "Hafiz Asif"), ("1386", "Mubashir Ahmed"), ("2006", "Afzal"),
        ("2090", "T M Zafar"), ("574", "STW Najaf Shah"), ("714", "Abid"),
        ("2295", "M Raza"), ("2103", "Tahir Shafi")
    ]

    for belt_no, name in initial_members:
        c.execute("""
            INSERT OR IGNORE INTO members (belt_no, name, father_name, cnic, mobile, join_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (belt_no, name, 'N/A', f"CNIC-{belt_no}", 'N/A', '2025-12-01'))

    conn.commit()
    conn.close()

init_db()

# Data Helpers
def get_members():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM members ORDER BY name ASC", conn)
    conn.close()
    return df

def get_users():
    conn = get_connection()
    df = pd.read_sql_query("SELECT username, full_name, role, status FROM users ORDER BY username ASC", conn)
    conn.close()
    return df

# 4. Initialize Session State
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "user_role" not in st.session_state:
    st.session_state.user_role = ""
if "full_name" not in st.session_state:
    st.session_state.full_name = ""

# --- LOGIN SCREEN ---
if not st.session_state.authenticated:
    logo_base64 = get_base64_image("logo.png")
    header_logo_html = f'<img src="data:image/png;base64,{logo_base64}" style="height: 110px; margin-bottom: 12px; display: block; margin-left: auto; margin-right: auto;">' if logo_base64 else ''

    st.markdown(f"""
        <div class="header-container">
            {header_logo_html}
            <div class="main-title">FAMILY WELFARE SYSTEM</div>
            <div class="dept-title">Traffic Police Punjab</div>
            <div class="tagline-text">A Digital Welfare & Financial Management Portal for Traffic Wardens</div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 15px;">
                <h3 style="color: #0b192c; font-weight: 700; margin-bottom: 0px;">🔐 System Login Portal</h3>
                <p style="color: #666666; font-size: 0.95rem;">Enter your credentials to access the portal</p>
            </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            login_user = st.text_input("Username")
            login_pass = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Sign In")

        if login_submit:
            conn = get_connection()
            c = conn.cursor()
            c.execute("SELECT username, password, full_name, role, status FROM users WHERE username = ?", (login_user.strip(),))
            user_row = c.fetchone()
            conn.close()

            if user_row:
                u_name, u_pass, f_name, u_role, u_status = user_row
                if u_pass == login_pass:
                    if u_status == "Disabled":
                        st.error("This user account has been disabled. Please contact an Administrator.")
                    else:
                        st.session_state.authenticated = True
                        st.session_state.username = u_name
                        st.session_state.full_name = f_name
                        st.session_state.user_role = u_role
                        st.rerun()
                else:
                    st.error("Invalid Username or Password.")
            else:
                st.error("Invalid Username or Password.")

    st.stop()

# 5. Sidebar Navigation
IMAGE_PATH = "logo.png"

if os.path.exists(IMAGE_PATH):
    sb_col1, sb_col2, sb_col3 = st.sidebar.columns([1, 2, 1])
    with sb_col2:
        st.image(IMAGE_PATH, use_container_width=True)

st.sidebar.markdown("<h3 style='text-align: center;'>🛡️ Welfare Portal</h3>", unsafe_allow_html=True)
st.sidebar.markdown(f"**User:** {st.session_state.full_name} ({st.session_state.user_role})")
st.sidebar.markdown("---")

nav_options = [
    "🏠 Home Dashboard", 
    "📋 Members Directory",
    "✏️ Edit Member Profile",
    "👤 Register New Member", 
    "💳 Record Monthly Payment", 
    "📊 Paid Monthly Report", 
    "⚠️ Unpaid Defaulters List", 
    "🔍 Individual Ledger"
]

if st.session_state.user_role == "Admin":
    nav_options.append("🗑️ Manage & Delete Member")
    nav_options.append("⚙️ User Administration")

menu = st.sidebar.radio("Navigation Menu", nav_options)

bottom_container = st.sidebar.container()
with bottom_container:
    st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.session_state.user_role = ""
        st.session_state.full_name = ""
        st.rerun()

# 6. Header
logo2_base64 = get_base64_image("logo2.png") or get_base64_image("logo.png")
logo_html = f'<img src="data:image/png;base64,{logo2_base64}" style="height: 120px; margin-bottom: 15px; display: block; margin-left: auto; margin-right: auto;">' if logo2_base64 else ''

st.markdown(f"""
    <div class="header-container">
        {logo_html}
        <div class="main-title">FAMILY WELFARE SYSTEM</div>
        <div class="dept-title">Traffic Police Punjab</div>
        <div class="tagline-text">A Digital Welfare & Financial Management Portal for Traffic Wardens</div>
    </div>
""", unsafe_allow_html=True)

# 7. Routing

# --- HOME DASHBOARD ---
if menu == "🏠 Home Dashboard":
    st.subheader("📌 System Overview & Quick Summary")
    
    current_month_str = datetime.now().strftime("%Y-%m")
    conn = get_connection()
    
    total_members = pd.read_sql_query("SELECT COUNT(*) as cnt FROM members", conn).iloc[0]['cnt']
    total_collected = pd.read_sql_query("SELECT SUM(amount) as total FROM payments", conn).iloc[0]['total'] or 0.0
    monthly_collected = pd.read_sql_query(f"SELECT SUM(amount) as total FROM payments WHERE month_year = '{current_month_str}'", conn).iloc[0]['total'] or 0.0
    paid_count = pd.read_sql_query(f"SELECT COUNT(DISTINCT belt_no) as cnt FROM payments WHERE month_year = '{current_month_str}'", conn).iloc[0]['cnt']
    defaulters_count = max(0, total_members - paid_count)
    
    conn.close()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Registered Wardens", f"{total_members:,}")
    m2.metric("Total Fund Reserve", f"Rs. {total_collected:,.0f}")
    m3.metric(f"Collection ({current_month_str})", f"Rs. {monthly_collected:,.0f}")
    m4.metric(f"Pending Defaulters ({current_month_str})", f"{defaulters_count} Wardens")

    st.markdown("<br>", unsafe_allow_html=True)
    st.success("✅ **Database Operational:** All member records ready for updating and processing.")

# --- MEMBERS DIRECTORY ---
elif menu == "📋 Members Directory":
    st.subheader("📋 All Registered Warden Members Directory")

    conn = get_connection()
    query = """
        SELECT 
            m.belt_no AS 'Belt No',
            m.name AS 'Full Name',
            m.father_name AS "Father's Name",
            m.cnic AS 'CNIC Number',
            m.mobile AS 'Mobile No',
            m.join_date AS 'Join Date',
            COALESCE(SUM(p.amount), 0.0) AS 'Total Contribution (Rs.)'
        FROM members m
        LEFT JOIN payments p ON m.belt_no = p.belt_no
        GROUP BY m.belt_no, m.name, m.father_name, m.cnic, m.mobile, m.join_date
        ORDER BY m.name ASC
    """
    df_all_members = pd.read_sql_query(query, conn)
    conn.close()

    if not df_all_members.empty:
        search_term = st.text_input("🔍 Search by Name or Belt Number", "")
        if search_term.strip():
            df_all_members = df_all_members[
                df_all_members['Full Name'].str.contains(search_term, case=False, na=False) |
                df_all_members['Belt No'].str.contains(search_term, case=False, na=False)
            ]

        st.dataframe(df_all_members, use_container_width=True)
        st.caption(f"Showing **{len(df_all_members)}** warden members.")

        csv = df_all_members.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export Members List (CSV)", csv, "All_Warden_Members.csv", "text/csv")
    else:
        st.warning("No registered members found in database.")

# --- EDIT MEMBER PROFILE ---
elif menu == "✏️ Edit Member Profile":
    st.subheader("✏️ Edit Warden Profile Details")

    members_df = get_members()
    if members_df.empty:
        st.warning("No members available to edit.")
    else:
        member_options = {f"{row['name']} (Belt No: {row['belt_no']})": row['belt_no'] for _, row in members_df.iterrows()}
        selected_display = st.selectbox("Select Warden to Edit", list(member_options.keys()))
        selected_belt_no = member_options[selected_display]

        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT belt_no, name, father_name, cnic, mobile, join_date FROM members WHERE belt_no = ?", (selected_belt_no,))
        current_data = c.fetchone()
        conn.close()

        if current_data:
            c_belt, c_name, c_father, c_cnic, c_mobile, c_date = current_data

            try:
                parsed_date = datetime.strptime(str(c_date), "%Y-%m-%d").date()
            except (ValueError, TypeError):
                parsed_date = datetime.today().date()

            with st.form("edit_member_form"):
                st.info(f"Editing Warden Record for **Belt No: {c_belt}**")
                
                col_x, col_y = st.columns(2)
                with col_x:
                    edit_name = st.text_input("Full Name *", value=c_name)
                    edit_father = st.text_input("Father's Name", value=c_father if c_father != 'N/A' else '')
                    edit_belt = st.text_input("Belt Number (Unique Key)", value=c_belt, disabled=True)
                with col_y:
                    edit_cnic = st.text_input("CNIC Number", value=c_cnic if c_cnic != f"CNIC-{c_belt}" else '')
                    edit_mobile = st.text_input("Mobile Number", value=c_mobile if c_mobile != 'N/A' else '')
                    edit_join_date = st.date_input("Join Date", value=parsed_date)

                save_changes = st.form_submit_button("💾 Save Changes")

            if save_changes:
                if not edit_name.strip():
                    st.error("Name field cannot be left blank.")
                else:
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute("""
                        UPDATE members
                        SET name = ?, father_name = ?, cnic = ?, mobile = ?, join_date = ?
                        WHERE belt_no = ?
                    """, (
                        edit_name.strip(),
                        edit_father.strip() or 'N/A',
                        edit_cnic.strip() or f"CNIC-{selected_belt_no}",
                        edit_mobile.strip() or 'N/A',
                        str(edit_join_date),
                        selected_belt_no
                    ))
                    conn.commit()
                    conn.close()
                    st.success(f"Member details for **{edit_name}** (Belt No: {selected_belt_no}) successfully updated!")
                    st.rerun()

# --- REGISTER MEMBER ---
elif menu == "👤 Register New Member":
    st.subheader("📋 Register New Warden Member")

    with st.form("register_form", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        with col_a:
            name = st.text_input("Full Name *")
            father_name = st.text_input("Father's Name")
            belt_no = st.text_input("Belt No. (Unique ID) *")
        with col_b:
            cnic = st.text_input("CNIC Number")
            mobile = st.text_input("Mobile Number")
            amount = st.number_input("Initial Deposit (Rs.) *", min_value=1000.0, step=100.0, value=1000.0)
            submitted_date = st.date_input("Submission Date", value=datetime.today())

        submit_btn = st.form_submit_button("Submit Registration")

    if submit_btn:
        if not name or not belt_no:
            st.error("Please provide both Full Name and Belt Number.")
        else:
            try:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO members (belt_no, name, father_name, cnic, mobile, join_date) VALUES (?, ?, ?, ?, ?, ?)",
                    (belt_no.strip(), name.strip(), father_name.strip() or 'N/A', cnic.strip() or f"CNIC-{belt_no.strip()}", mobile.strip() or 'N/A', str(submitted_date))
                )
                month_year = submitted_date.strftime("%Y-%m")
                c.execute(
                    "INSERT INTO payments (belt_no, amount, payment_date, month_year) VALUES (?, ?, ?, ?)",
                    (belt_no.strip(), amount, str(submitted_date), month_year)
                )
                conn.commit()
                conn.close()
                st.success(f"Member **{name}** (Belt No: {belt_no}) successfully registered!")
            except sqlite3.IntegrityError:
                st.error("Error: Belt No already exists in the database.")

# --- RECORD PAYMENT ---
elif menu == "💳 Record Monthly Payment":
    st.subheader("💵 Record Monthly Contribution")
    
    members_df = get_members()
    if members_df.empty:
        st.warning("No members registered yet.")
    else:
        member_options = {f"{row['name']} (Belt No: {row['belt_no']})": row['belt_no'] for _, row in members_df.iterrows()}
        selected_display = st.selectbox("Select Warden Member *", list(member_options.keys()))
        selected_belt_no = member_options[selected_display]

        with st.form("payment_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                payment_amount = st.number_input("Amount Deposited (Rs.) *", min_value=1000.0, step=100.0, value=1000.0)
                payment_date = st.date_input("Deposit Date", value=datetime.today())
            with c2:
                payment_month = st.date_input("Contribution Month", value=datetime.today())

            submit_payment = st.form_submit_button("Save Payment Record")

        if submit_payment:
            target_month_year = payment_month.strftime("%Y-%m")
            conn = get_connection()
            c = conn.cursor()
            c.execute(
                "INSERT INTO payments (belt_no, amount, payment_date, month_year) VALUES (?, ?, ?, ?)",
                (selected_belt_no, payment_amount, str(payment_date), target_month_year)
            )
            conn.commit()
            conn.close()
            st.success(f"Payment of Rs. {payment_amount:,.2f} recorded for {selected_display} for period {target_month_year}.")

# --- PAID REPORT ---
elif menu == "📊 Paid Monthly Report":
    st.subheader("📊 Submitted Funds Report")
    
    col_m, col_y = st.columns(2)
    selected_month = col_m.selectbox("Select Month", ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"], index=datetime.today().month-1)
    selected_year = col_y.number_input("Select Year", min_value=2020, max_value=2030, value=datetime.today().year)
    
    target_period = f"{selected_year}-{selected_month}"
    
    conn = get_connection()
    query = f"""
        SELECT 
            m.belt_no AS 'Belt No',
            m.name AS 'Name',
            m.mobile AS 'Mobile No',
            p.amount AS 'Amount Paid (Rs.)',
            p.payment_date AS 'Deposit Date'
        FROM payments p
        JOIN members m ON p.belt_no = m.belt_no
        WHERE p.month_year = '{target_period}'
        ORDER BY m.name ASC
    """
    df_paid = pd.read_sql_query(query, conn)
    conn.close()

    if not df_paid.empty:
        st.dataframe(df_paid, use_container_width=True)
        st.metric("Total Monthly Collection", f"Rs. {df_paid['Amount Paid (Rs.)'].sum():,.2f}")
        csv = df_paid.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export Paid List (CSV)", csv, f"Paid_Report_{target_period}.csv", "text/csv")
    else:
        st.info(f"No deposits recorded for period {target_period}.")

# --- UNPAID DEFAULTERS LIST ---
elif menu == "⚠️ Unpaid Defaulters List":
    st.subheader("⚠️ Pending Contribution Defaulters")
    
    col_m, col_y = st.columns(2)
    selected_month = col_m.selectbox("Select Month", ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"], index=datetime.today().month-1)
    selected_year = col_y.number_input("Select Year", min_value=2020, max_value=2030, value=datetime.today().year)
    
    target_period = f"{selected_year}-{selected_month}"

    conn = get_connection()
    query = f"""
        SELECT 
            m.belt_no AS 'Belt No',
            m.name AS 'Name',
            m.mobile AS 'Mobile No',
            m.join_date AS 'Registration Date'
        FROM members m
        WHERE m.belt_no NOT IN (
            SELECT belt_no FROM payments WHERE month_year = '{target_period}'
        )
        ORDER BY m.name ASC
    """
    df_unpaid = pd.read_sql_query(query, conn)
    conn.close()

    if not df_unpaid.empty:
        st.dataframe(df_unpaid, use_container_width=True)
        st.error(f"Total Pending Defaulters: {len(df_unpaid)} Wardens")
        csv = df_unpaid.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export Defaulters List (CSV)", csv, f"Defaulters_{target_period}.csv", "text/csv")
    else:
        st.success(f"All members have deposited their welfare funds for {target_period}.")

# --- INDIVIDUAL LEDGER ---
elif menu == "🔍 Individual Ledger":
    st.subheader("👤 Individual Warden Deposit History")
    
    members_df = get_members()
    if members_df.empty:
        st.warning("No members registered yet.")
    else:
        member_options = {f"{row['name']} (Belt No: {row['belt_no']})": row['belt_no'] for _, row in members_df.iterrows()}
        selected_display = st.selectbox("Select Warden", list(member_options.keys()))
        selected_belt_no = member_options[selected_display]

        conn = get_connection()
        member_info = pd.read_sql_query(f"SELECT * FROM members WHERE belt_no = '{selected_belt_no}'", conn).iloc[0]
        history_df = pd.read_sql_query(f"""
            SELECT 
                month_year AS 'Contribution Month',
                amount AS 'Amount Paid (Rs.)',
                payment_date AS 'Deposit Date'
            FROM payments 
            WHERE belt_no = '{selected_belt_no}'
            ORDER BY payment_date DESC
        """, conn)
        conn.close()

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.write(f"**Name:** {member_info['name']}")
        c1.write(f"**Father's Name:** {member_info['father_name']}")
        c2.write(f"**Belt No:** {member_info['belt_no']}")
        c2.write(f"**CNIC:** {member_info['cnic']}")
        c3.write(f"**Mobile:** {member_info['mobile']}")
        c3.write(f"**Registration Date:** {member_info['join_date']}")
        st.markdown("---")

        if not history_df.empty:
            st.dataframe(history_df, use_container_width=True)
            st.metric("Total Cumulative Contribution", f"Rs. {history_df['Amount Paid (Rs.)'].sum():,.2f}")
            csv = history_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Export Member Ledger (CSV)", csv, f"Ledger_{selected_belt_no}.csv", "text/csv")
        else:
            st.info("No deposit history found for this member.")

# --- MANAGE & DELETE MEMBER (ADMIN ONLY) ---
elif menu == "🗑️ Manage & Delete Member" and st.session_state.user_role == "Admin":
    st.subheader("🗑️ Delete Warden Record")

    members_df = get_members()
    if members_df.empty:
        st.warning("No registered members found in the database.")
    else:
        member_options = {f"{row['name']} (Belt No: {row['belt_no']})": row['belt_no'] for _, row in members_df.iterrows()}
        selected_display = st.selectbox("Select Warden to Remove *", list(member_options.keys()))
        selected_belt_no = member_options[selected_display]

        conn = get_connection()
        member_info = pd.read_sql_query(f"SELECT * FROM members WHERE belt_no = '{selected_belt_no}'", conn).iloc[0]
        conn.close()

        st.warning(f"⚠️ **Warning:** You are selecting **{member_info['name']}** (Belt No: **{member_info['belt_no']}**) for permanent removal.")
        
        confirm = st.checkbox("I confirm that I want to delete this warden and all associated payment history.")
        
        if st.button("Permanently Delete Member", type="primary"):
            if confirm:
                conn = get_connection()
                c = conn.cursor()
                c.execute("DELETE FROM payments WHERE belt_no = ?", (selected_belt_no,))
                c.execute("DELETE FROM members WHERE belt_no = ?", (selected_belt_no,))
                conn.commit()
                conn.close()
                st.success(f"Member **{member_info['name']}** (Belt No: {selected_belt_no}) has been deleted.")
                st.rerun()
            else:
                st.error("Please check the confirmation box to proceed with deletion.")

# --- USER ADMINISTRATION (ADMIN ONLY) ---
elif menu == "⚙️ User Administration" and st.session_state.user_role == "Admin":
    st.subheader("⚙️ System User Administration")

    tab1, tab2 = st.tabs(["👤 Existing Users", "➕ Create New User"])

    with tab1:
        st.markdown("#### **Active System Users**")
        users_df = get_users()
        st.dataframe(users_df, use_container_width=True)

        st.markdown("---")
        st.markdown("#### **Modify or Disable User Account**")
        
        user_list = users_df['username'].tolist()
        selected_user = st.selectbox("Select User to Modify", user_list)

        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT username, password, full_name, role, status FROM users WHERE username = ?", (selected_user,))
        target_user = c.fetchone()
        conn.close()

        if target_user:
            with st.form("edit_user_form"):
                e_u_name, e_u_pass, e_f_name, e_role, e_status = target_user
                
                col1, col2 = st.columns(2)
                with col1:
                    new_full_name = st.text_input("Full Name", value=e_f_name)
                    new_password = st.text_input("New Password", value=e_u_pass, type="password")
                with col2:
                    new_role = st.selectbox("Role", ["Admin", "Operator"], index=0 if e_role == "Admin" else 1)
                    new_status = st.selectbox("Account Status", ["Active", "Disabled"], index=0 if e_status == "Active" else 1)

                update_btn = st.form_submit_button("Update User Profile")

            if update_btn:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "UPDATE users SET full_name = ?, password = ?, role = ?, status = ? WHERE username = ?",
                    (new_full_name.strip(), new_password, new_role, new_status, selected_user)
                )
                conn.commit()
                conn.close()
                st.success(f"User **{selected_user}** successfully updated!")
                st.rerun()

    with tab2:
        st.markdown("#### **Register New System User**")
        with st.form("create_user_form", clear_on_submit=True):
            col_a, col_b = st.columns(2)
            with col_a:
                new_username = st.text_input("Username *")
                new_full_name = st.text_input("Full Name *")
                new_password = st.text_input("Password *", type="password")
            with col_b:
                new_role = st.selectbox("User Role *", ["Operator", "Admin"])
                new_status = st.selectbox("Initial Status *", ["Active", "Disabled"])

            create_btn = st.form_submit_button("Create User Account")

        if create_btn:
            if not new_username or not new_full_name or not new_password:
                st.error("Please fill in all required fields.")
            else:
                try:
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO users (username, password, full_name, role, status) VALUES (?, ?, ?, ?, ?)",
                        (new_username.strip().lower(), new_password, new_full_name.strip(), new_role, new_status)
                    )
                    conn.commit()
                    conn.close()
                    st.success(f"User account **{new_username}** ({new_role}) successfully created!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error(f"Error: Username '{new_username}' already exists.")
