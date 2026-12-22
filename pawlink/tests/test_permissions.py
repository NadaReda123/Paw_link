import unittest
from tests.base import DBTestCase
import permissions as perm
import database as db


class TestPermissionsTable(unittest.TestCase):
    def test_visitor_can_only_view(self):
        self.assertTrue(perm.can(None, "view_clinics"))
        self.assertTrue(perm.can(None, "view_listings"))
        self.assertFalse(perm.can(None, "add_listing"))
        self.assertFalse(perm.can(None, "manage_clinics"))

    def test_user_permissions(self):
        u = {"role": "user"}
        for p in ("add_listing", "delete_own_listing", "favorite", "view_clinics"):
            self.assertTrue(perm.can(u, p), p)
        for p in ("manage_clinics", "manage_locations", "manage_services", "moderate_listings"):
            self.assertFalse(perm.can(u, p), p)

    def test_admin_has_everything_a_user_has_plus_admin_rights(self):
        a = {"role": "admin"}
        self.assertTrue(perm.USER <= perm.ADMIN)
        for p in ("manage_clinics", "manage_locations", "manage_services", "moderate_listings"):
            self.assertTrue(perm.can(a, p), p)

    def test_unknown_role_is_treated_as_visitor(self):
        self.assertFalse(perm.can({"role": "hacker"}, "add_listing"))

    def test_require_raises(self):
        with self.assertRaises(PermissionError):
            perm.require({"role": "user"}, "manage_clinics")
        perm.require({"role": "admin"}, "manage_clinics")  # no error


class TestPermissionsEnforcedInDatabase(DBTestCase):
    def test_user_cannot_manage_clinics(self):
        data = {"name": "X", "address": "Maadi"}
        with self.assertRaises(PermissionError):
            db.save_clinic(self.user, data, [])
        with self.assertRaises(PermissionError):
            db.delete_clinic(self.user, 1)
        with self.assertRaises(PermissionError):
            db.save_clinic(None, data, [])

    def test_user_cannot_manage_locations_or_services(self):
        with self.assertRaises(PermissionError):
            db.add_location(self.user, "Zamalek")
        with self.assertRaises(PermissionError):
            db.rename_location(self.user, "Maadi", "Maadi 2")
        with self.assertRaises(PermissionError):
            db.delete_location(self.user, "Maadi")
        with self.assertRaises(PermissionError):
            db.add_service(self.user, "X-Ray")
        with self.assertRaises(PermissionError):
            db.delete_service(self.user, "Surgery")

    def test_user_cannot_delete_someone_elses_listing(self):
        db.add_listing("Rex", "Dog", 12, "Male", "d", "Cairo", None, self.admin["id"])
        rex = [l for l in db.get_listings() if l["name"] == "Rex"][0]
        with self.assertRaises(PermissionError):
            db.delete_listing(self.user, rex["id"])
        with self.assertRaises(PermissionError):
            db.delete_listing(None, rex["id"])

    def test_admin_can_moderate_any_listing(self):
        first = db.get_listings()[0]          # owned by the normal user
        db.delete_listing(self.admin, first["id"])
        self.assertIsNone(db.get_listing(first["id"]))
