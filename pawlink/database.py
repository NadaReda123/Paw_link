"""PawLink - SQLite database layer (matches the ERD).
Tables: users, clinics, services, clinic_services, adoption_listings, pets, favorites
"""
import sqlite3, hashlib, os
from permissions import require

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
CREATE TABLE IF NOT EXISTS locations(            -- areas managed by the admin
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    city TEXT DEFAULT 'Cairo'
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
    ensure_locations(con)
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


def _get_user(con, user_id):
    row = con.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return dict(row) if row else None


def update_name(user, name):
    """Change the display name of the logged-in user. Returns the updated user dict."""
    require(user, "edit_profile")
    name = (name or "").strip()
    if not name:
        raise ValueError("Name is required")
    con = connect()
    con.execute("UPDATE users SET name=? WHERE id=?", (name, user["id"]))
    con.commit()
    updated = _get_user(con, user["id"])
    con.close()
    return updated


def change_password(user, old_password, new_password):
    """Change the password after checking the current one. Returns the updated user dict."""
    require(user, "edit_profile")
    con = connect()
    try:
        ok = con.execute("SELECT 1 FROM users WHERE id=? AND password=?",
                         (user["id"], hash_pw(old_password or ""))).fetchone()
        if not ok:
            raise ValueError("Current password is incorrect")
        if len(new_password or "") < 6:
            raise ValueError("New password must be at least 6 characters")
        if new_password == old_password:
            raise ValueError("New password must be different from the current one")
        con.execute("UPDATE users SET password=? WHERE id=?", (hash_pw(new_password), user["id"]))
        con.commit()
        return _get_user(con, user["id"])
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
    rows = con.execute("SELECT name FROM locations ORDER BY name").fetchall()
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


def save_clinic(user, data, services, clinic_id=None):
    """Admin only: add (clinic_id=None) or update a clinic. Area must be an admin-defined location."""
    require(user, "manage_clinics")
    if not data.get("name", "").strip():
        raise ValueError("Clinic name is required.")
    if not location_exists(data.get("address", "")):
        raise ValueError("Choose a valid location (managed by the admin).")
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
    for sv in services:
        r = con.execute("SELECT id FROM services WHERE name=?", (sv,)).fetchone()
        if r:
            con.execute("INSERT INTO clinic_services VALUES(?,?)", (clinic_id, r[0]))
    con.commit()
    con.close()
    return clinic_id


def delete_clinic(user, clinic_id):
    require(user, "manage_clinics")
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
    rows = con.execute("SELECT name FROM locations ORDER BY name").fetchall()
    con.close()
    return [r[0] for r in rows]


def add_listing(name, pet_type, age_months, gender, description, location, image_path, user_id,
                contact_name="", contact_phone=""):
    if not location_exists(location):
        raise ValueError("Choose a valid location.")
    con = connect()
    con.execute("INSERT INTO adoption_listings(name,type,age,gender,description,location,image_path,"
                "contact_name,contact_phone,user_id) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (name, pet_type, age_months, gender, description, location, image_path,
                 contact_name, contact_phone, user_id))
    con.commit()
    con.close()


def delete_listing(user, listing_id):
    """Owner can delete own listing; admin can delete ANY listing (moderation)."""
    listing = get_listing(listing_id)
    if listing is None:
        raise ValueError("Listing not found.")
    is_owner = user is not None and listing["user_id"] == user["id"]
    if is_owner:
        require(user, "delete_own_listing")
    else:
        require(user, "moderate_listings")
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


# ---------------------------------------------------------------- locations (admin)
DEFAULT_LOCATIONS = ["Cairo", "Giza", "Nasr City", "Maadi", "Heliopolis", "6th of October"]


def ensure_locations(con):
    """Fill the locations table the first time (also migrates older databases)."""
    if con.execute("SELECT COUNT(*) FROM locations").fetchone()[0] == 0:
        names = set(DEFAULT_LOCATIONS)
        names |= {r[0] for r in con.execute("SELECT DISTINCT address FROM clinics") if r[0]}
        names |= {r[0] for r in con.execute("SELECT DISTINCT location FROM adoption_listings") if r[0]}
        for n in sorted(names):
            con.execute("INSERT OR IGNORE INTO locations(name) VALUES(?)", (n,))


def location_exists(name):
    con = connect()
    r = con.execute("SELECT 1 FROM locations WHERE name=?", ((name or "").strip(),)).fetchone()
    con.close()
    return r is not None


def add_location(user, name):
    require(user, "manage_locations")
    name = (name or "").strip()
    if not name:
        raise ValueError("Location name is required.")
    con = connect()
    try:
        con.execute("INSERT INTO locations(name) VALUES(?)", (name,))
        con.commit()
    except sqlite3.IntegrityError:
        raise ValueError("This location already exists.")
    finally:
        con.close()


def rename_location(user, old, new):
    """Renames the location everywhere (clinics, listings, pets)."""
    require(user, "manage_locations")
    new = (new or "").strip()
    if not new:
        raise ValueError("Location name is required.")
    con = connect()
    try:
        con.execute("UPDATE locations SET name=? WHERE name=?", (new, old))
        con.execute("UPDATE clinics SET address=? WHERE address=?", (new, old))
        con.execute("UPDATE adoption_listings SET location=? WHERE location=?", (new, old))
        con.execute("UPDATE pets SET location=? WHERE location=?", (new, old))
        con.commit()
    except sqlite3.IntegrityError:
        con.rollback()
        raise ValueError("This location already exists.")
    finally:
        con.close()


def delete_location(user, name):
    """Only unused locations can be deleted."""
    require(user, "manage_locations")
    con = connect()
    used = (con.execute("SELECT COUNT(*) FROM clinics WHERE address=?", (name,)).fetchone()[0]
            + con.execute("SELECT COUNT(*) FROM adoption_listings WHERE location=?", (name,)).fetchone()[0])
    if used:
        con.close()
        raise ValueError("Location is used by clinics or listings; rename it or remove them first.")
    con.execute("DELETE FROM locations WHERE name=?", (name,))
    con.commit()
    con.close()


# ---------------------------------------------------------------- services (admin)
def add_service(user, name, description=""):
    require(user, "manage_services")
    name = (name or "").strip()
    if not name:
        raise ValueError("Service name is required.")
    con = connect()
    try:
        con.execute("INSERT INTO services(name,description) VALUES(?,?)", (name, description))
        con.commit()
    except sqlite3.IntegrityError:
        raise ValueError("This service already exists.")
    finally:
        con.close()


def delete_service(user, name):
    require(user, "manage_services")
    con = connect()
    con.execute("DELETE FROM services WHERE name=?", (name,))
    con.commit()
    con.close()
