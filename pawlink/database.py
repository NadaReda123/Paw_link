"""PawLink - SQLite database layer (matches the ERD).
Tables: users, clinics, services, clinic_services, adoption_listings, pets, favorites
"""
import sqlite3, hashlib, os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pawlink.db")


def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'            -- 'user' or 'admin'
);
CREATE TABLE IF NOT EXISTS clinics(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT,                                -- area, e.g. 'Nasr City'
    city TEXT DEFAULT 'Cairo',
    phone TEXT,
    working_hours TEXT,
    description TEXT,
    rating REAL DEFAULT 0,
    reviews INTEGER DEFAULT 0,
    image_path TEXT,
    user_id INTEGER REFERENCES users(id)         -- admin who manages the clinic
);
CREATE TABLE IF NOT EXISTS services(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);
CREATE TABLE IF NOT EXISTS clinic_services(
    clinic_id INTEGER NOT NULL REFERENCES clinics(id) ON DELETE CASCADE,
    service_id INTEGER NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    PRIMARY KEY(clinic_id, service_id)
);
CREATE TABLE IF NOT EXISTS adoption_listings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    age INTEGER,                                 -- stored in MONTHS
    gender TEXT,
    description TEXT,
    location TEXT,
    image_path TEXT,
    contact_name TEXT,
    contact_phone TEXT,
    user_id INTEGER REFERENCES users(id)         -- owner of the listing
);
CREATE TABLE IF NOT EXISTS pets(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    age INTEGER,
    gender TEXT,
    description TEXT,
    image_path TEXT,
    location TEXT,
    contact_name TEXT,
    contact_phone TEXT
);
CREATE TABLE IF NOT EXISTS favorites(
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    listing_id INTEGER NOT NULL REFERENCES adoption_listings(id) ON DELETE CASCADE,
    PRIMARY KEY(user_id, listing_id)
);
"""


def init_db():
    con = connect()
    con.executescript(SCHEMA)
    if con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed(con)
    con.commit()
    con.close()


def seed(con):
    con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Nada Reda", "nada@met.edu.eg", hash_pw("1234"), "user"))
    con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Admin", "admin@pawlink.com", hash_pw("admin123"), "admin"))

    for s in ["Vaccination", "General Checkup", "Surgery", "Dental Care", "Lab Tests", "Pet Grooming"]:
        con.execute("INSERT INTO services(name) VALUES(?)", (s,))

    hrs = "Sat-Thu: 9:00 AM - 10:00 PM | Fri: 2:00 PM - 10:00 PM"
    clinics = [
        ("Happy Paws Clinic", "Nasr City", "+20 100 111 2222", 4.8, 124, "clinic_happy_paws.png",
         ["Vaccination", "General Checkup", "Surgery", "Dental Care", "Lab Tests", "Pet Grooming"]),
        ("PetCare Vet Center", "6th of October", "+20 100 222 3333", 4.6, 89, "clinic_petcare.png",
         ["Vaccination", "Dental Care", "Surgery"]),
        ("The Animal Hospital", "Maadi", "+20 100 333 4444", 4.5, 76, "clinic_animal_hospital.png",
         ["General Checkup", "Surgery", "Lab Tests"]),
        ("Paws & Claws Clinic", "Heliopolis", "+20 100 444 5555", 4.3, 58, "clinic_paws_claws.png",
         ["Vaccination", "Pet Grooming", "General Checkup"]),
    ]
    for name, area, phone, rating, rev, img, svcs in clinics:
        cur = con.execute(
            "INSERT INTO clinics(name,address,city,phone,working_hours,description,rating,reviews,image_path,user_id)"
            " VALUES(?,?,?,?,?,?,?,?,?,2)",
            (name, area, "Cairo", phone, hrs, f"{name} - caring for your pets.", rating, rev, img))
        for s in svcs:
            sid = con.execute("SELECT id FROM services WHERE name=?", (s,)).fetchone()[0]
            con.execute("INSERT INTO clinic_services VALUES(?,?)", (cur.lastrowid, sid))

    pets = [
        ("Luna", "Cat", 12, "Female", "Luna is a sweet and calm cat. She loves to be around people and is great with other pets. She's fully vaccinated and healthy.", "Cairo", "pet_luna.png"),
        ("Max", "Dog", 6, "Male", "Playful and friendly, great with kids.", "Giza", "pet_max.png"),
        ("Mochi", "Cat", 24, "Female", "Shy at first, but very affectionate once she feels safe.", "Heliopolis", "pet_mochi.png"),
        ("Bella", "Dog", 36, "Female", "Loves walks and outdoor time.", "6th of October", "pet_bella.png"),
    ]
    for n, t, a, g, d, loc, img in pets:
        con.execute("INSERT INTO adoption_listings(name,type,age,gender,description,location,image_path,"
                    "contact_name,contact_phone,user_id) VALUES(?,?,?,?,?,?,?,?,?,1)",
                    (n, t, a, g, d, loc, img, "Owner", "+20 100 555 6666"))


# ---------------------------------------------------------------- helpers
def age_text(months):
    if months is None:
        return ""
    if months < 12:
        return f"{months} month{'s' if months != 1 else ''}"
    y = months // 12
    return f"{y} year{'s' if y != 1 else ''}"


def parse_age(text):
    """'2 years' -> 24, '6 months' -> 6, '3' -> 36 (plain number = years). None if invalid."""
    t = text.strip().lower().split()
    if not t:
        return None
    try:
        n = float(t[0])
    except ValueError:
        return None
    if len(t) > 1 and t[1].startswith("month"):
        return int(n)
    return int(n * 12)


# ---------------------------------------------------------------- auth
def authenticate(email, password):
    con = connect()
    row = con.execute("SELECT * FROM users WHERE email=? AND password=?",
                      (email.strip(), hash_pw(password))).fetchone()
    con.close()
    return dict(row) if row else None


def register(name, email, password):
    con = connect()
    try:
        con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,'user')",
                    (name.strip(), email.strip(), hash_pw(password)))
        con.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        con.close()


# ---------------------------------------------------------------- clinics
def get_services():
    con = connect()
    rows = con.execute("SELECT * FROM services ORDER BY name").fetchall()
    con.close()
    return [dict(r) for r in rows]


def get_areas():
    con = connect()
    rows = con.execute("SELECT DISTINCT address FROM clinics ORDER BY address").fetchall()
    con.close()
    return [r[0] for r in rows]


def get_clinics(search="", service=None, area=None, limit=None):
    sql = "SELECT DISTINCT c.* FROM clinics c "
    params = []
    if service:
        sql += ("JOIN clinic_services cs ON cs.clinic_id=c.id "
                "JOIN services s ON s.id=cs.service_id AND s.name=? ")
        params.append(service)
    sql += "WHERE (c.name LIKE ? OR c.address LIKE ?) "
    params += [f"%{search}%", f"%{search}%"]
    if area:
        sql += "AND c.address=? "
        params.append(area)
    sql += "ORDER BY c.rating DESC"
    if limit:
        sql += f" LIMIT {int(limit)}"
    con = connect()
    rows = [dict(r) for r in con.execute(sql, params).fetchall()]
    for r in rows:
        r["services"] = clinic_services(r["id"], con)
    con.close()
    return rows


def clinic_services(clinic_id, con=None):
    own = con is None
    con = con or connect()
    rows = con.execute("SELECT s.name FROM services s JOIN clinic_services cs ON cs.service_id=s.id "
                       "WHERE cs.clinic_id=? ORDER BY s.name", (clinic_id,)).fetchall()
    if own:
        con.close()
    return [r[0] for r in rows]


def get_clinic(clinic_id):
    con = connect()
    row = con.execute("SELECT * FROM clinics WHERE id=?", (clinic_id,)).fetchone()
    if not row:
        con.close()
        return None
    d = dict(row)
    d["services"] = clinic_services(clinic_id, con)
    con.close()
    return d


def save_clinic(data, services, clinic_id=None):
    """Admin: add (clinic_id=None) or update a clinic."""
    con = connect()
    f = ("name", "address", "phone", "working_hours", "description")
    if clinic_id is None:
        cur = con.execute("INSERT INTO clinics(name,address,phone,working_hours,description,image_path)"
                          " VALUES(?,?,?,?,?,?)", [data.get(k, "") for k in f] + [data.get("image_path")])
        clinic_id = cur.lastrowid
    else:
        con.execute("UPDATE clinics SET name=?,address=?,phone=?,working_hours=?,description=? WHERE id=?",
                    [data.get(k, "") for k in f] + [clinic_id])
        con.execute("DELETE FROM clinic_services WHERE clinic_id=?", (clinic_id,))
    for s in services:
        r = con.execute("SELECT id FROM services WHERE name=?", (s,)).fetchone()
        if r:
            con.execute("INSERT INTO clinic_services VALUES(?,?)", (clinic_id, r[0]))
    con.commit()
    con.close()


def delete_clinic(clinic_id):
    con = connect()
    con.execute("DELETE FROM clinics WHERE id=?", (clinic_id,))
    con.commit()
    con.close()


# ---------------------------------------------------------------- adoption
def get_listings(search="", pet_type=None, age_filter=None, location=None, user_id=None):
    sql = "SELECT * FROM adoption_listings WHERE (name LIKE ? OR type LIKE ?) "
    params = [f"%{search}%", f"%{search}%"]
    if pet_type:
        sql += "AND type=? "; params.append(pet_type)
    if location:
        sql += "AND location=? "; params.append(location)
    if user_id:
        sql += "AND user_id=? "; params.append(user_id)
    if age_filter == "Under 1 year":
        sql += "AND age < 12 "
    elif age_filter == "1 - 3 years":
        sql += "AND age BETWEEN 12 AND 36 "
    elif age_filter == "Over 3 years":
        sql += "AND age > 36 "
    sql += "ORDER BY id DESC"
    con = connect()
    rows = [dict(r) for r in con.execute(sql, params).fetchall()]
    con.close()
    return rows


def get_listing(listing_id):
    con = connect()
    row = con.execute("SELECT * FROM adoption_listings WHERE id=?", (listing_id,)).fetchone()
    con.close()
    return dict(row) if row else None


def get_locations():
    con = connect()
    rows = con.execute("SELECT DISTINCT location FROM adoption_listings ORDER BY location").fetchall()
    con.close()
    return [r[0] for r in rows]


def add_listing(name, pet_type, age_months, gender, description, location, image_path, user_id,
                contact_name="", contact_phone=""):
    con = connect()
    con.execute("INSERT INTO adoption_listings(name,type,age,gender,description,location,image_path,"
                "contact_name,contact_phone,user_id) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (name, pet_type, age_months, gender, description, location, image_path,
                 contact_name, contact_phone, user_id))
    con.commit()
    con.close()


def delete_listing(listing_id):
    con = connect()
    con.execute("DELETE FROM adoption_listings WHERE id=?", (listing_id,))
    con.commit()
    con.close()


# ---------------------------------------------------------------- favorites
def is_favorite(user_id, listing_id):
    con = connect()
    r = con.execute("SELECT 1 FROM favorites WHERE user_id=? AND listing_id=?", (user_id, listing_id)).fetchone()
    con.close()
    return r is not None


def toggle_favorite(user_id, listing_id):
    con = connect()
    if is_favorite(user_id, listing_id):
        con.execute("DELETE FROM favorites WHERE user_id=? AND listing_id=?", (user_id, listing_id))
        res = False
    else:
        con.execute("INSERT INTO favorites VALUES(?,?)", (user_id, listing_id))
        res = True
    con.commit()
    con.close()
    return res


def get_favorites(user_id):
    con = connect()
    rows = con.execute("SELECT a.* FROM adoption_listings a JOIN favorites f ON f.listing_id=a.id "
                       "WHERE f.user_id=?", (user_id,)).fetchall()
    con.close()
    return [dict(r) for r in rows]
