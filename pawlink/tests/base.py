import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database as db


class DBTestCase(unittest.TestCase):
    """Every test gets a fresh temporary SQLite database with the seed data."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self._old = db.DB_PATH
        db.DB_PATH = os.path.join(self._dir.name, "test.db")
        db.init_db()
        self.user = db.authenticate("nada@met.edu.eg", "1234")
        self.admin = db.authenticate("admin@pawlink.com", "admin123")

    def tearDown(self):
        db.DB_PATH = self._old
        self._dir.cleanup()
