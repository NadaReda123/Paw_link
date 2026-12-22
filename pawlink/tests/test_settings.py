import unittest
from tests.base import DBTestCase
import permissions as perm
import database as db


class TestSettings(DBTestCase):
    def test_edit_profile_permission(self):
        self.assertTrue(perm.can({"role": "user"}, "edit_profile"))
        self.assertFalse(perm.can(None, "edit_profile"))

    def test_update_name(self):
        u = db.update_name(self.user, "  Nada R.  ")
        self.assertEqual(u["name"], "Nada R.")
        self.assertEqual(db.authenticate("nada@met.edu.eg", "1234")["name"], "Nada R.")

    def test_update_name_rejects_empty_and_visitor(self):
        with self.assertRaises(ValueError):
            db.update_name(self.user, "   ")
        with self.assertRaises(PermissionError):
            db.update_name(None, "X")

    def test_change_password(self):
        db.change_password(self.user, "1234", "newpass1")
        self.assertIsNone(db.authenticate("nada@met.edu.eg", "1234"))
        self.assertIsNotNone(db.authenticate("nada@met.edu.eg", "newpass1"))

    def test_change_password_validation(self):
        with self.assertRaises(ValueError):
            db.change_password(self.user, "wrong", "newpass1")
        with self.assertRaises(ValueError):
            db.change_password(self.user, "1234", "123")
        with self.assertRaises(ValueError):
            db.change_password(self.user, "1234", "1234")
        self.assertIsNotNone(db.authenticate("nada@met.edu.eg", "1234"))

    def test_change_password_visitor_denied(self):
        with self.assertRaises(PermissionError):
            db.change_password(None, "1234", "newpass1")


if __name__ == "__main__":
    unittest.main()
