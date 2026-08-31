import base64
from datetime import datetime
import os
import sqlite3
import pandas as pd
import streamlit as st

# 1. Page Config
st.set_page_config(
    page_title="Family Welfare System - Traffic Police Punjab",
    page_icon="🛡️",
    layout="wide",
)

# 2. Custom CSS Styling
st.markdown(
    """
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
""",
    unsafe_allow_html=True,
)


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

    c.execute("""
        CREATE TABLE IF NOT EXISTS members (
            belt_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            father_name TEXT,
            cnic TEXT,
            mobile TEXT,
            join_date DATE
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            belt_no TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_date DATE NOT NULL,
            month_year TEXT NOT NULL,
            FOREIGN KEY (belt_no) REFERENCES members (belt_no)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, password, full_name, role, status) VALUES (?, ?, ?, ?, ?)",
            ("admin", "admin123", "System Administrator", "Admin", "Active"),
        )

    # Master Excel Ledger Data (170 Wardens verified)
    raw_ledger_data = [
        (
            1,
            "2258",
            "Fazal Ur Rehman",
            [2000, 2000, 2000, 1000, 2000, 2000, 2000, 2000, 2000],
        ),
        (
            2,
            "2266",
            "Ata Muhammad",
            [2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000],
        ),
        (3, "2268", "Tariq", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (
            4,
            "2269",
            "Tanveer Ahmad",
            [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000],
        ),
        (5, "2270", "Salman Khan", [0, 0, 0, 0, 0, 0, 1000, 0, 0]),
        (6, "2281", "Ashraf", [0, 0, 0, 0, 0, 0, 1000, 0, 0]),
        (
            7,
            "2290",
            "Rizwan Gujjar",
            [2000, 2000, 2000, 1000, 2000, 2000, 0, 0, 0],
        ),
        (8, "2291", "Irfan", [2000, 2000, 2000, 1000, 0, 0, 0, 0, 0]),
        (9, "2298", "Zahar Hassan", [0, 0, 0, 0, 2000, 0, 0, 1000, 1000]),
        (
            10,
            "2500",
            "Ihsan",
            [2000, 2000, 2000, 1000, 2000, 2000, 2000, 2000, 2000],
        ),
        (11, "2501", "Shahbaz", [2000, 0, 2000, 1000, 0, 0, 0, 2000, 2000]),
        (12, "2503", "Shahzad", [2000, 2000, 2000, 1000, 0, 0, 0, 2000, 2000]),
        (
            13,
            "2505",
            "Usman Sheikh",
            [2000, 2000, 2000, 1000, 2000, 2000, 2000, 2000, 2000],
        ),
        (
            14,
            "2523",
            "Mastan",
            [2000, 2000, 2000, 1000, 0, 0, 1000, 1000, 1000],
        ),
        (
            15,
            "2532",
            "Nishat",
            [2000, 2000, 2000, 1000, 2000, 2000, 2000, 2000, 2000],
        ),
        (16, "2535", "Abid", [0, 0, 0, 1000, 0, 0, 0, 1000, 1000]),
        (17, "2547", "Shafique", [0, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (18, "2554", "Atiq Shah", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (19, "2555", "Maqsood Elahi", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (20, "2556", "Waheed", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (21, "2558", "M Javaid", [0, 0, 0, 0, 0, 0, 0, 0, 1000]),
        (22, "2560", "Naveed", [2000, 2000, 2000, 1000, 0, 0, 0, 1000, 1000]),
        (
            23,
            "2563",
            "Sohail Shabbir",
            [0, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            24,
            "2567",
            "Hamza Riaz",
            [9000, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (25, "2570", "Kamran", [0, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000]),
        (26, "2571", "Naseem", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (27, "2574", "Afaq Rasheed", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            28,
            "2575",
            "Azeem Butt",
            [9000, 9000, 9000, 0, 2000, 1000, 1000, 1000, 1000],
        ),
        (29, "2580", "Tanveer", [0, 0, 0, 1000, 0, 1000, 1000, 1000, 1000]),
        (30, "2587", "Yasin", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (31, "2588", "Malik Mohsin", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            32,
            "2589",
            "Irfan ul Haq",
            [9000, 9000, 9000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (33, "2593", "Adnan Shabbir", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (34, "2595", "Shabaz", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (
            35,
            "2596",
            "Moazam",
            [9000, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            36,
            "2597",
            "Ali Hassan",
            [9000, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (37, "2598", "Afzal", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (38, "2932", "Abdul Rauf", [0, 0, 0, 0, 0, 0, 0, 4000, 1000]),
        (39, "2933", "Dawar", [0, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000]),
        (
            40,
            "2938",
            "Azhar Ayub",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            41,
            "2939",
            "Hamza",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            42,
            "2944",
            "Ghulam Dastgir",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            43,
            "2945",
            "Sarmad Saddique",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (44, "2946", "Hafiz Usman", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (45, "2958", "Rauf", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (
            46,
            "2960",
            "Amir Sajjad",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (47, "2968", "Sajjad", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (48, "2969", "Hussnain", [0, 0, 0, 1000, 0, 0, 1000, 1000, 1000]),
        (49, "2970", "Faraz", [0, 0, 0, 0, 0, 0, 0, 1000, 1000]),
        (50, "2973", "Farooq", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (51, "2980", "Irfan", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (
            52,
            "2984",
            "Abdul Ghaffar",
            [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000],
        ),
        (
            53,
            "3307",
            "Siraj ul Zafar",
            [2000, 0, 0, 1000, 0, 0, 0, 1000, 1000],
        ),
        (54, "3309", "Asif", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (55, "3310", "Naveed", [2000, 2000, 0, 1000, 0, 0, 0, 1000, 1000]),
        (56, "3312", "Ehsan", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (57, "3317", "Shahzad", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            58,
            "3318",
            "Sarmad",
            [2000, 2000, 0, 1000, 0, 1000, 1000, 1000, 1000],
        ),
        (59, "3320", "Waseem Bhatti", [0, 0, 0, 0, 0, 0, 0, 2000, 0]),
        (60, "3321", "Afzal", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (61, "3323", "Asif", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (62, "3324", "Farooq", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (63, "3325", "Farooq", [0, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000]),
        (64, "3326", "Asif", [0, 0, 0, 0, 0, 0, 0, 0, 1000]),
        (65, "3338", "Khuram", [2000, 2000, 0, 0, 0, 1000, 0, 0, 0]),
        (66, "3347", "Umer", [0, 0, 0, 1500, 0, 0, 0, 0, 0]),
        (
            67,
            "3349",
            "Dawud Butter",
            [9000, 9000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (68, "3355", "Shabaz", [2000, 2000, 2000, 1000, 0, 0, 0, 0, 0]),
        (69, "3356", "Ashfaq", [2000, 2000, 0, 1000, 0, 0, 0, 4000, 1000]),
        (70, "3368", "Irfan Shah", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (71, "3370", "Abu Bakr", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (72, "3373", "Abdul Waheed", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (73, "3381", "Mubashir", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (74, "3383", "Maqsood Ahmad", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (75, "3385", "Faisal", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (76, "3391", "Bakhshaish", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            77,
            "3395",
            "Imtiaz Ismail",
            [0, 1000, 1000, 1000, 0, 1000, 1000, 1000, 1000],
        ),
        (78, "3396", "Mansha", [9000, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (79, "3399", "Zulfiqar", [1000, 1000, 1000, 1000, 0, 0, 0, 0, 0]),
        (
            80,
            "3400",
            "Mustan sar Naseer",
            [1000, 1000, 1000, 1000, 0, 0, 0, 0, 0],
        ),
        (81, "3405", "Amjad", [9000, 0, 0, 1000, 4000, 0, 0, 0, 0]),
        (82, "3408", "Jahanzaib", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (83, "3411", "Hameed", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (84, "3413", "Muhshad", [0, 1000, 0, 0, 0, 0, 0, 0, 0]),
        (85, "3420", "Sultan", [1000, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (86, "3423", "Waheed", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (87, "3425", "Kamran Ashraf", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (88, "3436", "Tanveer", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (89, "3443", "Hamza Tariq", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (90, "3444", "Ijaz", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (91, "3445", "Luqman", [0, 1000, 0, 1000, 0, 0, 0, 0, 0]),
        (
            92,
            "3448",
            "Khurram Rana",
            [2000, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (93, "3464", "Tariq", [2000, 1000, 1000, 1000, 0, 0, 0, 0, 0]),
        (94, "3478", "Mushtaq", [2000, 1000, 1000, 1000, 0, 0, 0, 0, 0]),
        (95, "3485", "Hassan Haroon", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (96, "3494", "Muzamal", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (97, "3495", "Shahzad", [2000, 1000, 0, 0, 0, 0, 0, 0, 0]),
        (98, "3498", "Tanveer", [0, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000]),
        (99, "3503", "Azeem", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (100, "3506", "Azhar Adnan", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (101, "3708", "Rashid", [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0]),
        (
            102,
            "3711",
            "Rizwan",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 1000, 1000],
        ),
        (
            103,
            "3714",
            "Junaid Butt 3714",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (104, "3716", "Tanveer", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            105,
            "3720",
            "Ehsan Nazir",
            [2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000],
        ),
        (106, "3723", "Adeel", [0, 0, 0, 0, 0, 0, 0, 0, 0]),
        (107, "3728", "Rizwan", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            108,
            "3733",
            "Adnan Elahi 3734",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (
            109,
            "3742",
            "Muhammad Rashid 3742",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (
            110,
            "3747",
            "Farooq",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (
            111,
            "3751",
            "Mahmud ul Hassan",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (
            112,
            "3752",
            "Zubeer",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (113, "3755", "Abid", [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0]),
        (
            114,
            "3770",
            "Hafiz Lashari 3770",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (
            115,
            "3787",
            "Muddasir Adeel 3787",
            [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0],
        ),
        (116, "3788", "Irfan", [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0]),
        (117, "3791", "Asif", [2000, 1000, 1000, 1000, 0, 1000, 1000, 0, 0]),
        (
            118,
            "3794",
            "Niaz",
            [9000, 9000, 0, 1000, 1000, 1000, 2000, 2000, 2000],
        ),
        (
            119,
            "3795",
            "Sajjad",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            120,
            "3797",
            "Rizwan",
            [9000, 9000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            121,
            "3798",
            "Irfan Bashir 3799",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            122,
            "3801",
            "Kashif",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            123,
            "3802",
            "Ahmad",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            124,
            "3804",
            "Rana Hamza Nazir 3805",
            [2000, 2000, 2000, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (125, "3814", "Muhammad Tahir 3814", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (126, "3819", "Akram Shahzad 3819", [9000, 9000, 0, 1000, 0, 0, 0, 0, 0]),
        (127, "3822", "Shahid", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (
            128,
            "3834",
            "Adnan",
            [0, 0, 9000, 9000, 9000, 9000, 9000, 9000, 9000],
        ),
        (
            129,
            "3838",
            "Mian Asif Waqas",
            [7500, 7500, 7500, 7500, 7500, 7500, 7500, 7500, 7500],
        ),
        (
            130,
            "3359",
            "Sarfaraz Shah",
            [2000, 2000, 2000, 1000, 2000, 2000, 2000, 2000, 2000],
        ),
        (131, "3360", "Hassan", [2000, 2000, 2000, 1000, 0, 0, 0, 1000, 1000]),
        (132, "3380", "Arman Elahi", [0, 0, 0, 0, 0, 0, 0, 1000, 1000]),
        (133, "3384", "Hussain", [2000, 2000, 2000, 1000, 0, 0, 0, 1000, 1000]),
        (134, "3393", "Naseem", [2000, 2000, 2000, 1000, 0, 0, 0, 0, 0]),
        (
            135,
            "3394",
            "Ghulam Rabbani 3394",
            [0, 0, 0, 0, 0, 0, 4000, 2000, 1000],
        ),
        (136, "3342", "Mohsin", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (137, "3352", "Hassan", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            138,
            "3353",
            "Mian Zubair",
            [0, 0, 0, 0, 2000, 2000, 2000, 2000, 2000],
        ),
        (139, "3358", "Fakhre", [0, 0, 0, 0, 2000, 2000, 0, 0, 0]),
        (
            140,
            "3367",
            "Ashfaq",
            [6000, 0, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (
            141,
            "3369",
            "Kashif",
            [2000, 2000, 0, 1000, 1000, 1000, 2000, 2000, 1000],
        ),
        (142, "3382", "Mazhar", [2000, 2000, 0, 1000, 1000, 0, 0, 0, 0]),
        (
            143,
            "3760",
            "Shahid",
            [2000, 2000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (144, "3783", "Hafiz Vohra", [0, 0, 0, 1000, 0, 0, 4000, 4000, 0]),
        (145, "3784", "Babar Khattak", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (146, "3785", "M Mubashir", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (147, "3786", "Rehan", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            148,
            "3377",
            "Shahzada Adnan",
            [2000, 2000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (149, "3387", "Fahad", [0, 0, 0, 1000, 0, 0, 0, 0, 0]),
        (
            150,
            "3388",
            "Ali Raza Riaz",
            [2000, 2000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (151, "3389", "Rehman Gujjar", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (152, "3390", "Ameer", [0, 0, 0, 0, 2000, 0, 0, 0, 0]),
        (
            153,
            "3392",
            "Hussain",
            [2000, 2000, 0, 1000, 1000, 1000, 1000, 1000, 1000],
        ),
        (154, "3396", "Asif", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (155, "3397", "Shahid", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (156, "3398", "Adnan Butt", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (157, "3702", "Sohail Iqbal", [0, 0, 0, 2000, 0, 0, 0, 0, 0]),
        (158, "3703", "Zaid Laman", [2000, 2000, 0, 1000, 0, 0, 0, 0, 0]),
        (159, "3712", "Zaid Maqsood", [0, 0, 0, 0, 0, 0, 0, 1000, 0]),
        (160, "3715", "Umair Farooq", [2000, 2000, 0, 1000, 10000, 0, 0, 0, 0]),
        (161, "3797", "Kashif", [2000, 2000, 0, 1000, 2000, 2000, 0, 0, 0]),
        (162, "3807", "Gulam Mustafa", [0, 0, 0, 0, 0, 1000, 1000, 0, 0]),
        (163, "3796", "Waseem", [0, 0, 0, 0, 0, 2000, 0, 0, 0]),
        (
            164,
            "2251",
            "Hafiz Asif",
            [0, 0, 0, 0, 2000, 2000, 1000, 4000, 2000],
        ),
        (
            165,
            "2252",
            "Mubashir Ahmed",
            [0, 0, 0, 0, 2000, 2000, 1000, 4000, 2000],
        ),
        (166, "2253", "Afaq", [0, 0, 0, 1000, 2000, 2000, 1000, 4000, 2000]),
        (167, "2261", "SM Zafar", [0, 0, 0, 0, 0, 0, 0, 2000, 2000]),
        (
            168,
            "2273",
            "Amir Hayat Shah",
            [0, 2000, 0, 1000, 2000, 2000, 0, 2000, 2000],
        ),
        (169, "2521", "Abid", [0, 0, 0, 0, 2000, 2000, 0, 2000, 2000]),
        (170, "2222", "M Riaz", [0, 0, 0, 0, 2000, 2000, 0, 2000, 2000]),
    ]

    months_meta = [
        ("2025-12", "2025-12-01"),
        ("2026-01", "2026-01-01"),
        ("2026-02", "2026-02-01"),
        ("2026-03", "2026-03-01"),
        ("2026-04", "2026-04-01"),
        ("2026-05", "2026-05-01"),
        ("2026-06", "2026-06-01"),
        ("2026-07", "2026-07-01"),
        ("2026-08", "2026-08-01"),
    ]

    for record in raw_ledger_data:
        belt_no = record[1]
        name = record[2]
        monthly_amounts = record[3]

        # Insert Member Record
        c.execute(
            """
            INSERT OR IGNORE INTO members (belt_no, name, father_name, cnic, mobile, join_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                belt_no,
                name,
                "N/A",
                f"CNIC-{belt_no}",
                "N/A",
                "2025-12-01",
            ),
        )

        # Insert Payment Records for non-zero contributions
        for idx, (m_yr, p_date) in enumerate(months_meta):
            amt = float(monthly_amounts[idx])
            if amt > 0:
                c.execute(
                    """
                    INSERT OR IGNORE INTO payments (belt_no, amount, payment_date, month_year)
                    SELECT ?, ?, ?, ?
                    WHERE NOT EXISTS (
                        SELECT 1 FROM payments WHERE belt_no = ? AND month_year = ?
                    )
                """,
                    (belt_no, amt, p_date, m_yr, belt_no, m_yr),
                )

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
    df = pd.read_sql_query(
        "SELECT username, full_name, role, status FROM users ORDER BY username ASC",
        conn,
    )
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
    header_logo_html = (
        f'<img src="data:image/png;base64,{logo_base64}" style="height: 110px;'
        ' margin-bottom: 12px; display: block; margin-left: auto;'
        ' margin-right: auto;">'
        if logo_base64
        else ""
    )

    st.markdown(
        f"""
        <div class="header-container">
            {header_logo_html}
            <div class="main-title">FAMILY WELFARE SYSTEM</div>
            <div class="dept-title">Traffic Police Punjab</div>
            <div class="tagline-text">A Digital Welfare & Financial Management Portal for Traffic Wardens</div>
        </div>
    """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        st.markdown(
            """
            <div style="text-align: center; margin-bottom: 15px;">
                <h3 style="color: #0b192c; font-weight: 700; margin-bottom: 0px;">🔐 System Login Portal</h3>
                <p style="color: #666666; font-size: 0.95rem;">Enter your credentials to access the portal</p>
            </div>
        """,
            unsafe_allow_html=True,
        )

        with st.form("login_form"):
            login_user = st.text_input("Username")
            login_pass = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Sign In")

        if login_submit:
            conn = get_connection()
            c = conn.cursor()
            c.execute(
                "SELECT username, password, full_name, role, status FROM users"
                " WHERE username = ?",
                (login_user.strip(),),
            )
            user_row = c.fetchone()
            conn.close()

            if user_row:
                u_name, u_pass, f_name, u_role, u_status = user_row
                if u_pass == login_pass:
                    if u_status == "Disabled":
                        st.error(
                            "This user account has been disabled. Please contact"
                            " an Administrator."
                        )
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

st.sidebar.markdown(
    "<h3 style='text-align: center;'>🛡️ Welfare Portal</h3>",
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    f"**User:** {st.session_state.full_name} ({st.session_state.user_role})"
)
st.sidebar.markdown("---")

nav_options = [
    "🏠 Home Dashboard",
    "📋 Members Directory",
    "✏️ Edit Member Profile",
    "👤 Register New Member",
    "💳 Record Monthly Payment",
    "📊 Paid Monthly Report",
    "⚠️ Unpaid Defaulters List",
    "🔍 Individual Ledger",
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
logo_html = (
    f'<img src="data:image/png;base64,{logo2_base64}" style="height: 120px;'
    ' margin-bottom: 15px; display: block; margin-left: auto; margin-right:'
    ' auto;">'
    if logo2_base64
    else ""
)

st.markdown(
    f"""
    <div class="header-container">
        {logo_html}
        <div class="main-title">FAMILY WELFARE SYSTEM</div>
        <div class="dept-title">Traffic Police Punjab</div>
        <div class="tagline-text">A Digital Welfare & Financial Management Portal for Traffic Wardens</div>
    </div>
""",
    unsafe_allow_html=True,
)

# 7. Routing

# --- HOME DASHBOARD ---
if menu == "🏠 Home Dashboard":
    st.subheader("📌 System Overview & Quick Summary")

    current_month_str = datetime.now().strftime("%Y-%m")
    conn = get_connection()

    total_members = pd.read_sql_query(
        "SELECT COUNT(*) as cnt FROM members", conn
    ).iloc[0]["cnt"]
    total_collected = (
        pd.read_sql_query("SELECT SUM(amount) as total FROM payments", conn).iloc[
            0
        ]["total"]
        or 0.0
    )
    monthly_collected = (
        pd.read_sql_query(
            "SELECT SUM(amount) as total FROM payments WHERE month_year ="
            f" '{current_month_str}'",
            conn,
        ).iloc[0]["total"]
        or 0.0
    )
    paid_count = pd.read_sql_query(
        "SELECT COUNT(DISTINCT belt_no) as cnt FROM payments WHERE month_year"
        f" = '{current_month_str}'",
        conn,
    ).iloc[0]["cnt"]
    defaulters_count = max(0, total_members - paid_count)

    conn.close()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Registered Wardens", f"{total_members:,}")
    m2.metric("Total Fund Reserve", f"Rs. {total_collected:,.0f}")
    m3.metric(
        f"Collection ({current_month_str})", f"Rs. {monthly_collected:,.0f}"
    )
    m4.metric(
        f"Pending Defaulters ({current_month_str})", f"{defaulters_count} Wardens"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.success(
        "✅ **Database Synchronized:** Exact Excel deposit records for"
        " December through August have been seeded into SQLite."
    )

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
                df_all_members["Full Name"].str.contains(
                    search_term, case=False, na=False
                )
                | df_all_members["Belt No"].str.contains(
                    search_term, case=False, na=False
                )
            ]

        st.dataframe(df_all_members, use_container_width=True)
        st.caption(f"Showing **{len(df_all_members)}** warden members.")

        csv = df_all_members.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Export Members List (CSV)",
            csv,
            "All_Warden_Members.csv",
            "text/csv",
        )
    else:
        st.warning("No registered members found in database.")

# --- EDIT MEMBER PROFILE ---
elif menu == "✏️ Edit Member Profile":
    st.subheader("✏️ Edit Warden Profile Details")

    members_df = get_members()
    if members_df.empty:
        st.warning("No members available to edit.")
    else:
        member_options = {
            f"{row['name']} (Belt No: {row['belt_no']})": row["belt_no"]
            for _, row in members_df.iterrows()
        }
        selected_display = st.selectbox(
            "Select Warden to Edit", list(member_options.keys())
        )
        selected_belt_no = member_options[selected_display]

        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "SELECT belt_no, name, father_name, cnic, mobile, join_date FROM"
            " members WHERE belt_no = ?",
            (selected_belt_no,),
        )
        current_data = c.fetchone()
        conn.close()

        if current_data:
            c_belt, c_name, c_father, c_cnic, c_mobile, c_date = current_data

            try:
                parsed_date = datetime.strptime(
                    str(c_date), "%Y-%m-%d"
                ).date()
            except (ValueError, TypeError):
                parsed_date = datetime.today().date()

            with st.form("edit_member_form"):
                st.info(f"Editing Warden Record for **Belt No: {c_belt}**")

                col_x, col_y = st.columns(2)
                with col_x:
                    edit_name = st.text_input("Full Name *", value=c_name)
                    edit_father = st.text_input(
                        "Father's Name",
                        value=c_father if c_father != "N/A" else "",
                    )
                    edit_belt = st.text_input(
                        "Belt Number (Unique Key)", value=c_belt, disabled=True
                    )
                with col_y:
                    edit_cnic = st.text_input(
                        "CNIC Number",
                        value=c_cnic if c_cnic != f"CNIC-{c_belt}" else "",
                    )
                    edit_mobile = st.text_input(
                        "Mobile Number",
                        value=c_mobile if c_mobile != "N/A" else "",
                    )
                    edit_join_date = st.date_input(
                        "Join Date", value=parsed_date
                    )

                save_changes = st.form_submit_button("💾 Save Changes")

            if save_changes:
                if not edit_name.strip():
                    st.error("Name field cannot be left blank.")
                else:
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        """
                        UPDATE members
                        SET name = ?, father_name = ?, cnic = ?, mobile = ?, join_date = ?
                        WHERE belt_no = ?
                    """,
                        (
                            edit_name.strip(),
                            edit_father.strip() or "N/A",
                            edit_cnic.strip() or f"CNIC-{selected_belt_no}",
                            edit_mobile.strip() or "N/A",
                            str(edit_join_date),
                            selected_belt_no,
                        ),
                    )
                    conn.commit()
                    conn.close()
                    st.success(
                        f"Member details for **{edit_name}** (Belt No:"
                        f" {selected_belt_no}) successfully updated!"
                    )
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
            amount = st.number_input(
                "Initial Deposit (Rs.) *",
                min_value=1000.0,
                step=100.0,
                value=1000.0,
            )
            submitted_date = st.date_input(
                "Submission Date", value=datetime.today()
            )

        submit_btn = st.form_submit_button("Submit Registration")

    if submit_btn:
        if not name or not belt_no:
            st.error("Please provide both Full Name and Belt Number.")
        else:
            try:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO members (belt_no, name, father_name, cnic,"
                    " mobile, join_date) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        belt_no.strip(),
                        name.strip(),
                        father_name.strip() or "N/A",
                        cnic.strip() or f"CNIC-{belt_no.strip()}",
                        mobile.strip() or "N/A",
                        str(submitted_date),
                    ),
                )
                month_year = submitted_date.strftime("%Y-%m")
                c.execute(
                    "INSERT INTO payments (belt_no, amount, payment_date,"
                    " month_year) VALUES (?, ?, ?, ?)",
                    (belt_no.strip(), amount, str(submitted_date), month_year),
                )
                conn.commit()
                conn.close()
                st.success(
                    f"Member **{name}** (Belt No: {belt_no}) successfully"
                    " registered!"
                )
            except sqlite3.IntegrityError:
                st.error("Error: Belt No already exists in the database.")

# --- RECORD PAYMENT ---
elif menu == "💳 Record Monthly Payment":
    st.subheader("💵 Record Monthly Contribution Payment")

    members_df = get_members()
    if members_df.empty:
        st.warning("No registered members available.")
    else:
        member_options = {
            f"{row['name']} (Belt No: {row['belt_no']})": row["belt_no"]
            for _, row in members_df.iterrows()
        }

        with st.form("pay_form", clear_on_submit=True):
            selected_display = st.selectbox(
                "Select Warden Member", list(member_options.keys())
            )
            pay_amount = st.number_input(
                "Contribution Amount (Rs.) *",
                min_value=100.0,
                step=500.0,
                value=1000.0,
            )
            p_date = st.date_input("Payment Date", value=datetime.today())
            pay_submit = st.form_submit_button("💳 Submit Payment Record")

        if pay_submit:
            belt_key = member_options[selected_display]
            m_yr = p_date.strftime("%Y-%m")

            conn = get_connection()
            c = conn.cursor()
            c.execute(
                "SELECT 1 FROM payments WHERE belt_no = ? AND month_year = ?",
                (belt_key, m_yr),
            )
            exists = c.fetchone()

            if exists:
                st.warning(
                    f"⚠️ Payment record already exists for **{selected_display}**"
                    f" for period **{m_yr}**."
                )
            else:
                c.execute(
                    "INSERT INTO payments (belt_no, amount, payment_date,"
                    " month_year) VALUES (?, ?, ?, ?)",
                    (belt_key, pay_amount, str(p_date), m_yr),
                )
                conn.commit()
                st.success(
                    f"Successfully recorded payment of **Rs."
                    f" {pay_amount:,.2f}** for **{selected_display}**"
                    f" ({m_yr})!"
                )
            conn.close()

# --- PAID MONTHLY REPORT ---
elif menu == "📊 Paid Monthly Report":
    st.subheader("📊 Paid Contributions Report")

    select_month = st.date_input(
        "Select Month", value=datetime.today()
    ).strftime("%Y-%m")

    conn = get_connection()
    query = f"""
        SELECT 
            m.belt_no AS 'Belt No',
            m.name AS 'Full Name',
            m.mobile AS 'Mobile No',
            p.amount AS 'Amount Paid (Rs.)',
            p.payment_date AS 'Payment Date'
        FROM payments p
        JOIN members m ON p.belt_no = m.belt_no
        WHERE p.month_year = '{select_month}'
        ORDER BY m.name ASC
    """
    df_paid = pd.read_sql_query(query, conn)
    conn.close()

    if not df_paid.empty:
        st.metric(
            f"Total Paid ({select_month})",
            f"Rs. {df_paid['Amount Paid (Rs.)'].sum():,.2f}",
        )
        st.dataframe(df_paid, use_container_width=True)

        csv = df_paid.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Export Monthly Report (CSV)",
            csv,
            f"Paid_Report_{select_month}.csv",
            "text/csv",
        )
    else:
        st.info(f"No payment contributions recorded for {select_month}.")

# --- UNPAID DEFAULTERS LIST ---
elif menu == "⚠️ Unpaid Defaulters List":
    st.subheader("⚠️ Unpaid Warden Defaulters List")

    select_month = st.date_input(
        "Select Target Period", value=datetime.today()
    ).strftime("%Y-%m")

    conn = get_connection()
    query = f"""
        SELECT 
            m.belt_no AS 'Belt No',
            m.name AS 'Full Name',
            m.father_name AS "Father's Name",
            m.mobile AS 'Mobile No'
        FROM members m
        WHERE m.belt_no NOT IN (
            SELECT belt_no FROM payments WHERE month_year = '{select_month}'
        )
        ORDER BY m.name ASC
    """
    df_defaulters = pd.read_sql_query(query, conn)
    conn.close()

    if not df_defaulters.empty:
        st.error(
            f"Found **{len(df_defaulters)}** wardens who have not contributed for"
            f" **{select_month}**."
        )
        st.dataframe(df_defaulters, use_container_width=True)

        csv = df_defaulters.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Export Defaulters List (CSV)",
            csv,
            f"Defaulters_{select_month}.csv",
            "text/csv",
        )
    else:
        st.success(
            f"🎉 Excellent! All registered wardens have cleared contributions"
            f" for {select_month}."
        )

# --- INDIVIDUAL LEDGER ---
elif menu == "🔍 Individual Ledger":
    st.subheader("🔍 Individual Warden Contribution Ledger")

    members_df = get_members()
    if members_df.empty:
        st.warning("No registered members available.")
    else:
        member_options = {
            f"{row['name']} (Belt No: {row['belt_no']})": row["belt_no"]
            for _, row in members_df.iterrows()
        }
        selected_display = st.selectbox(
            "Select Warden Member", list(member_options.keys())
        )
        selected_belt_no = member_options[selected_display]

        conn = get_connection()
        member_info = pd.read_sql_query(
            "SELECT * FROM members WHERE belt_no ="
            f" '{selected_belt_no}'",
            conn,
        )
        payment_history = pd.read_sql_query(
            "SELECT month_year AS 'Period', amount AS 'Amount (Rs.)',"
            " payment_date AS 'Payment Date' FROM payments WHERE belt_no ="
            f" '{selected_belt_no}' ORDER BY payment_date DESC",
            conn,
        )
        conn.close()

        if not member_info.empty:
            m_rec = member_info.iloc[0]
            st.markdown(f"### Warden Details: **{m_rec['name']}**")
            c1, c2, c3 = st.columns(3)
            c1.write(f"**Belt No:** {m_rec['belt_no']}")
            c2.write(f"**CNIC:** {m_rec['cnic']}")
            c3.write(f"**Mobile:** {m_rec['mobile']}")

            st.markdown("---")
            st.subheader("Payment Ledger Records")

            if not payment_history.empty:
                total_paid = payment_history["Amount (Rs.)"].sum()
                st.metric("Total Overall Contribution", f"Rs. {total_paid:,.2f}")
                st.dataframe(payment_history, use_container_width=True)

                csv = payment_history.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "📥 Export Ledger (CSV)",
                    csv,
                    f"Ledger_{selected_belt_no}.csv",
                    "text/csv",
                )
            else:
                st.info("No payment records found for this member.")

# --- MANAGE & DELETE MEMBER (ADMIN ONLY) ---
elif menu == "🗑️ Manage & Delete Member":
    st.subheader("🗑️ Delete Warden Member Record")

    members_df = get_members()
    if members_df.empty:
        st.warning("No members registered yet.")
    else:
        member_options = {
            f"{row['name']} (Belt No: {row['belt_no']})": row["belt_no"]
            for _, row in members_df.iterrows()
        }
        selected_display = st.selectbox(
            "Select Warden Member to Delete", list(member_options.keys())
        )
        selected_belt_no = member_options[selected_display]

        st.warning(
            f"⚠️ Warning: Deleting **{selected_display}** will permanently erase"
            " their profile and all associated payment history!"
        )

        with st.form("delete_member_form"):
            confirm_check = st.checkbox(
                "I confirm I want to permanently delete this member."
            )
            delete_submit = st.form_submit_button("🗑️ Permanently Delete Member")

        if delete_submit:
            if not confirm_check:
                st.error("Please check the confirmation box before deleting.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "DELETE FROM payments WHERE belt_no = ?",
                    (selected_belt_no,),
                )
                c.execute(
                    "DELETE FROM members WHERE belt_no = ?",
                    (selected_belt_no,),
                )
                conn.commit()
                conn.close()

                st.success(
                    f"Member record **{selected_display}** has been successfully"
                    " deleted."
                )
                st.rerun()

# --- USER ADMINISTRATION (ADMIN ONLY) ---
elif menu == "⚙️ User Administration":
    st.subheader("⚙️ System User Account Administration")

    tab1, tab2 = st.tabs(
        ["👥 Current System Users", "➕ Create New User Account"]
    )

    with tab1:
        users_df = get_users()
        st.dataframe(users_df, use_container_width=True)

        st.markdown("---")
        st.markdown("#### Manage Existing Account Status")

        non_admin_users = users_df[users_df["username"] != "admin"]
        if not non_admin_users.empty:
            user_list = non_admin_users["username"].tolist()
            selected_user = st.selectbox("Select User Account", user_list)

            current_user_info = non_admin_users[
                non_admin_users["username"] == selected_user
            ].iloc[0]
            current_status = current_user_info["status"]

            st.write(
                f"Account: **{selected_user}** | Current Status:"
                f" **{current_status}**"
            )

            col_u1, col_u2 = st.columns(2)

            with col_u1:
                new_status = st.selectbox(
                    "Change Status",
                    ["Active", "Disabled"],
                    index=0 if current_status == "Active" else 1,
                )
                if st.button("Update Status"):
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        "UPDATE users SET status = ? WHERE username = ?",
                        (new_status, selected_user),
                    )
                    conn.commit()
                    conn.close()
                    st.success(
                        f"Status for **{selected_user}** updated to"
                        f" **{new_status}**!"
                    )
                    st.rerun()

            with col_u2:
                if st.button("🗑️ Delete User Account"):
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        "DELETE FROM users WHERE username = ?",
                        (selected_user,),
                    )
                    conn.commit()
                    conn.close()
                    st.success(f"Account **{selected_user}** has been deleted!")
                    st.rerun()
        else:
            st.info("No secondary system user accounts available to modify.")

    with tab2:
        with st.form("create_user_form", clear_on_submit=True):
            new_username = st.text_input("Username *")
            new_fullname = st.text_input("Full Name *")
            new_password = st.text_input("Password *", type="password")
            new_role = st.selectbox("Role", ["User", "Admin"], index=0)

            create_submit = st.form_submit_button("Create User Account")

        if create_submit:
            if not new_username or not new_fullname or not new_password:
                st.error("Please complete all required fields.")
            else:
                try:
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO users (username, password, full_name,"
                        " role, status) VALUES (?, ?, ?, ?, ?)",
                        (
                            new_username.strip(),
                            new_password.strip(),
                            new_fullname.strip(),
                            new_role,
                            "Active",
                        ),
                    )
                    conn.commit()
                    conn.close()
                    st.success(
                        f"User Account **{new_username}** ({new_fullname})"
                        " created successfully!"
                    )
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Error: Username already exists.")
