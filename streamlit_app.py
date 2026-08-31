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
    
    # Ensure default admin exists
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, password, full_name, role, status) VALUES (?, ?, ?, ?, ?)",
            ("admin", "admin123", "System Administrator", "Admin", "Active")
        )

    # Complete list of 170 warden members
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
