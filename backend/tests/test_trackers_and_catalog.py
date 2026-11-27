import unittest

from backend.app.permissions import CATALOG, normalize_permission, normalize_report
from backend.app.trackers import normalize_trackers


class TrackerTests(unittest.TestCase):
    def test_mobsf_dict_format(self):
        report = {"trackers": {"detected_trackers": 2, "total_trackers": 400, "trackers": [
            {"name": "Google AdMob", "categories": "Advertisement", "url": "https://reports.exodus-privacy.eu.org/trackers/312"},
            {"name": "Google Firebase Analytics", "categories": "Analytics, Profiling", "url": "https://reports.exodus-privacy.eu.org/trackers/49"},
        ]}}
        trackers = normalize_trackers(report)
        self.assertEqual([t["name"] for t in trackers], ["Google AdMob", "Google Firebase Analytics"])
        self.assertEqual(trackers[0]["categories"], ["광고"])
        self.assertEqual(trackers[1]["categories"], ["사용 통계", "성향 분석"])

    def test_list_format_and_duplicates(self):
        trackers = normalize_trackers({"trackers": ["Facebook Login", {"name": "Facebook Login"}, {"name": ""}, 3]})
        self.assertEqual(trackers, [{"name": "Facebook Login", "categories": [], "url": ""}])

    def test_unsafe_url_removed(self):
        trackers = normalize_trackers({"trackers": [{"name": "X", "url": "javascript:alert(1)"}]})
        self.assertEqual(trackers[0]["url"], "")

    def test_missing_vs_empty(self):
        self.assertIsNone(normalize_trackers({}))
        self.assertEqual(normalize_trackers({"trackers": {"trackers": []}}), [])

    def test_report_includes_trackers(self):
        result = normalize_report({"permissions": {"android.permission.CAMERA": {}}, "trackers": {"trackers": []}}, "a.apk", "h")
        self.assertEqual(result["trackers"], [])


class CatalogTests(unittest.TestCase):
    def test_every_entry_has_fields(self):
        for key, entry in CATALOG.items():
            with self.subTest(key=key):
                self.assertTrue(entry["title"] and entry["description"] and entry["category"])
                self.assertIn(entry["level"], {"runtime", "special", "normal"})

    def test_short_and_full_names(self):
        self.assertTrue(normalize_permission("android.permission.CAMERA")["known"])
        self.assertTrue(normalize_permission("com.google.android.gms.permission.AD_ID")["known"])
        self.assertFalse(normalize_permission("com.example.permission.SECRET")["known"])


if __name__ == "__main__":
    unittest.main()
