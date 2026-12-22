# PawLink (Python + Tkinter + SQLite)

## Run
    pip install -r requirements.txt
    python main.py
Demo: nada@met.edu.eg / 1234 (user)  |  admin@pawlink.com / admin123 (admin)
(If you ran an older version, delete pawlink.db once so it is recreated.)

## Roles & permissions (permissions.py)
| Role    | Permissions |
|---------|-------------|
| visitor | view clinics, search clinics, view adoption listings |
| user    | visitor + add listing, delete OWN listing, favorites |
| admin   | user + manage clinics, manage services, manage locations (areas), moderate (delete ANY) listings |
Permissions are enforced inside database.py (PermissionError), not only in the UI.

## Unit tests (no GUI needed)
    python -m unittest discover -s tests -t . -v
