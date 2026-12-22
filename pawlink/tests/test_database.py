import sqlite3, unittest
from tests.base import DBTestCase
import database as db


class TestAuth(DBTestCase):
    def test_login_ok_and_wrong_password(self):
        self.assertEqual(self.user["role"], "user")
        self.assertEqual(self.admin["role"], "admin")
        self.assertIsNone(db.authenticate("nada@met.edu.eg", "wrong"))
        self.assertIsNone(db.authenticate("nobody@x.com", "1234"))

    def test_register_new_and_duplicate(self):
        self.assertTrue(db.register("Eman", "eman@met.edu.eg", "pw"))
        self.assertFalse(db.register("Eman 2", "eman@met.edu.eg", "pw"))
        self.assertEqual(db.authenticate("eman@met.edu.eg", "pw")["role"], "user")

    def test_password_is_hashed(self):
        con = db.connect()
        pw = con.execute("SELECT password FROM users WHERE email='nada@met.edu.eg'").fetchone()[0]
        con.close()
        self.assertNotEqual(pw, "1234")
        self.assertEqual(pw, db.hash_pw("1234"))


class TestHelpers(unittest.TestCase):
    def test_parse_age(self):
        self.assertEqual(db.parse_age("2 years"), 24)
        self.assertEqual(db.parse_age("6 months"), 6)
        self.assertEqual(db.parse_age("3"), 36)
        self.assertIsNone(db.parse_age("abc"))
        self.assertIsNone(db.parse_age(""))

    def test_age_text(self):
        self.assertEqual(db.age_text(6), "6 months")
        self.assertEqual(db.age_text(1), "1 month")
        self.assertEqual(db.age_text(12), "1 year")
        self.assertEqual(db.age_text(36), "3 years")


class TestClinics(DBTestCase):
    def test_seed_count_and_order(self):
        clinics = db.get_clinics()
        self.assertEqual(len(clinics), 4)
        ratings = [c["rating"] for c in clinics]
        self.assertEqual(ratings, sorted(ratings, reverse=True))

    def test_search_by_name_and_area(self):
        self.assertEqual([c["name"] for c in db.get_clinics("happy")], ["Happy Paws Clinic"])
        self.assertEqual(len(db.get_clinics("Maadi")), 1)
        self.assertEqual(db.get_clinics("zzz"), [])

    def test_filter_by_service_and_area(self):
        self.assertEqual(len(db.get_clinics(service="Surgery")), 3)
        self.assertEqual(len(db.get_clinics(service="Surgery", area="Maadi")), 1)
        self.assertEqual(db.get_clinics(service="Grooming-not-exist"), [])

    def test_get_clinic_details(self):
        c = db.get_clinic(1)
        self.assertEqual(c["name"], "Happy Paws Clinic")
        self.assertIn("Vaccination", c["services"])
        self.assertIsNone(db.get_clinic(999))


class TestAdminClinicCrud(DBTestCase):
    def test_add_update_delete(self):
        cid = db.save_clinic(self.admin, {"name": "New Vet", "address": "Giza", "phone": "1"},
                             ["Surgery", "Lab Tests"])
        self.assertEqual(db.get_clinic(cid)["services"], ["Lab Tests", "Surgery"])
        db.save_clinic(self.admin, {"name": "New Vet 2", "address": "Maadi"}, ["Surgery"], clinic_id=cid)
        c = db.get_clinic(cid)
        self.assertEqual((c["name"], c["address"], c["services"]), ("New Vet 2", "Maadi", ["Surgery"]))
        db.delete_clinic(self.admin, cid)
        self.assertIsNone(db.get_clinic(cid))

    def test_name_required_and_location_must_exist(self):
        with self.assertRaises(ValueError):
            db.save_clinic(self.admin, {"name": " ", "address": "Giza"}, [])
        with self.assertRaises(ValueError):
            db.save_clinic(self.admin, {"name": "X", "address": "Mars"}, [])

    def test_deleting_clinic_removes_its_services_links(self):
        db.delete_clinic(self.admin, 1)
        con = db.connect()
        n = con.execute("SELECT COUNT(*) FROM clinic_services WHERE clinic_id=1").fetchone()[0]
        con.close()
        self.assertEqual(n, 0)


class TestAdminLocations(DBTestCase):
    def test_seeded_locations(self):
        locs = db.get_locations()
        for l in ("Cairo", "Giza", "Nasr City", "Maadi", "Heliopolis", "6th of October"):
            self.assertIn(l, locs)

    def test_add_location_and_duplicates(self):
        db.add_location(self.admin, "Zamalek")
        self.assertIn("Zamalek", db.get_locations())
        with self.assertRaises(ValueError):
            db.add_location(self.admin, "Zamalek")
        with self.assertRaises(ValueError):
            db.add_location(self.admin, "   ")

    def test_rename_updates_clinics_and_listings(self):
        db.rename_location(self.admin, "Maadi", "New Maadi")
        self.assertNotIn("Maadi", db.get_locations())
        self.assertEqual(db.get_clinics("The Animal Hospital")[0]["address"], "New Maadi")
        db.add_listing("Tom", "Cat", 5, "Male", "d", "New Maadi", None, self.user["id"])
        db.rename_location(self.admin, "New Maadi", "Maadi")
        self.assertEqual([l for l in db.get_listings("Tom")][0]["location"], "Maadi")

    def test_cannot_delete_used_location_but_can_delete_unused(self):
        with self.assertRaises(ValueError):
            db.delete_location(self.admin, "Maadi")
        db.add_location(self.admin, "Zamalek")
        db.delete_location(self.admin, "Zamalek")
        self.assertNotIn("Zamalek", db.get_locations())

    def test_get_areas_matches_locations(self):
        self.assertEqual(db.get_areas(), db.get_locations())


class TestAdminServices(DBTestCase):
    def test_add_and_delete_service(self):
        db.add_service(self.admin, "X-Ray")
        self.assertIn("X-Ray", [s["name"] for s in db.get_services()])
        with self.assertRaises(ValueError):
            db.add_service(self.admin, "X-Ray")
        db.delete_service(self.admin, "X-Ray")
        self.assertNotIn("X-Ray", [s["name"] for s in db.get_services()])


class TestAdoption(DBTestCase):
    def test_seed_and_search(self):
        self.assertEqual(len(db.get_listings()), 4)
        self.assertEqual([l["name"] for l in db.get_listings("luna")], ["Luna"])

    def test_filters(self):
        self.assertEqual({l["type"] for l in db.get_listings(pet_type="Dog")}, {"Dog"})
        self.assertEqual([l["name"] for l in db.get_listings(age_filter="Under 1 year")], ["Max"])
        self.assertEqual({l["name"] for l in db.get_listings(age_filter="1 - 3 years")}, {"Luna", "Mochi", "Bella"})
        self.assertEqual(db.get_listings(age_filter="Over 3 years"), [])
        self.assertEqual([l["name"] for l in db.get_listings(location="Giza")], ["Max"])

    def test_add_listing_and_validation(self):
        db.add_listing("Coco", "Dog", 18, "Female", "Nice", "Giza", None, self.user["id"], "Nada", "123")
        coco = db.get_listings("Coco")[0]
        self.assertEqual((coco["age"], coco["location"], coco["contact_phone"]), (18, "Giza", "123"))
        with self.assertRaises(ValueError):
            db.add_listing("Bad", "Dog", 1, "Male", "d", "Atlantis", None, self.user["id"])

    def test_owner_can_delete_own_listing(self):
        db.add_listing("Coco", "Dog", 18, "Female", "Nice", "Giza", None, self.user["id"])
        coco = db.get_listings("Coco")[0]
        db.delete_listing(self.user, coco["id"])
        self.assertEqual(db.get_listings("Coco"), [])

    def test_my_pets(self):
        self.assertEqual(len(db.get_listings(user_id=self.user["id"])), 4)
        self.assertEqual(db.get_listings(user_id=self.admin["id"]), [])


class TestFavorites(DBTestCase):
    def test_toggle_and_list(self):
        lid = db.get_listings("Luna")[0]["id"]
        self.assertFalse(db.is_favorite(self.user["id"], lid))
        self.assertTrue(db.toggle_favorite(self.user["id"], lid))
        self.assertTrue(db.is_favorite(self.user["id"], lid))
        self.assertEqual([f["name"] for f in db.get_favorites(self.user["id"])], ["Luna"])
        self.assertFalse(db.toggle_favorite(self.user["id"], lid))
        self.assertEqual(db.get_favorites(self.user["id"]), [])

    def test_deleting_listing_removes_favorite(self):
        lid = db.get_listings("Luna")[0]["id"]
        db.toggle_favorite(self.user["id"], lid)
        db.delete_listing(self.admin, lid)
        self.assertEqual(db.get_favorites(self.user["id"]), [])


class TestMigration(DBTestCase):
    def test_locations_filled_for_old_database(self):
        con = db.connect()
        con.execute("DROP TABLE locations")
        con.commit(); con.close()
        db.init_db()                       # recreates + refills locations from existing data
        self.assertIn("Maadi", db.get_locations())


if __name__ == "__main__":
    unittest.main()
