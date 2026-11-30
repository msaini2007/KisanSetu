import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class KisanSetuV2StaticTests(unittest.TestCase):
    def setUp(self):
        self.app_source = (ROOT / "app.py").read_text(encoding="utf-8")
        self.db_source = (ROOT / "database.py").read_text(encoding="utf-8")
        self.schema = self.db_source

    def test_python_parses(self):
        ast.parse(self.app_source)
        ast.parse(self.db_source)

    def test_sqlite_is_not_used_by_deployed_app(self):
        self.assertNotIn("import sqlite3", self.app_source)
        self.assertNotIn("procurement.db", self.app_source)
        self.assertNotIn("/tmp/kisansetu_procurement.db", self.app_source)

    def test_local_sqlite_backend_exists(self):
        self.assertIn("sqlite3", self.db_source)
        self.assertIn("kisansetu.db", self.db_source)
        self.assertIn("SCHEMA_SQL", self.db_source)
        self.assertIn("seed_demo_data", self.db_source)

    def test_practical_registration_validation_exists(self):
        self.assertIn("mobile_registered", self.app_source)
        self.assertIn("name_crop_required", self.app_source)
        self.assertIn("valid_slot", self.app_source)

    def test_persistent_state_tables_exist(self):
        for table in (
            "farmers",
            "shipment_tracking",
            "tracking_updates",
            "farmer_effort",
            "lot_trace",
            "rejection_records",
            "app_state",
        ):
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", self.schema)

    def test_persistent_queue_and_token_helpers(self):
        self.assertIn("allocate_token_number", self.app_source)
        self.assertIn("get_current_queue_token", self.app_source)
        self.assertIn("advance_queue_token", self.app_source)

    def test_health_endpoint_exists(self):
        self.assertIn('@app.route("/api/health")', self.app_source)

    def test_project_branding_uses_kisansetu(self):
        self.assertIn("KisanSetu", self.app_source)
        self.assertIn("Kisan<span>Setu</span>", self.app_source)

    def test_farmer_portal_renderer_exists(self):
        self.assertIn("def _render_portal", self.app_source)
        self.assertIn('return _render_portal("farmer")', self.app_source)



if __name__ == "__main__":
    unittest.main()
