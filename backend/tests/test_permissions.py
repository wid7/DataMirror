import unittest

from backend.app.permissions import compare_reports, normalize_report


class PermissionTests(unittest.TestCase):
    def test_mapping_and_unknown_permission(self):
        report = normalize_report({
            "app_name": "예시",
            "permissions": {
                "android.permission.CAMERA": {"status": "dangerous"},
                "com.example.PRIVATE": {},
            },
        }, "example.apk", "abc")
        self.assertEqual(report["appName"], "예시")
        self.assertEqual(report["permissions"][0]["known"], True)
        self.assertEqual(report["permissions"][1]["known"], False)

    def test_comparison_uses_exact_permission_names(self):
        left = {"permissions": [{"name": "a"}, {"name": "b"}]}
        right = {"permissions": [{"name": "b"}, {"name": "c"}]}
        self.assertEqual(compare_reports(left, right), {
            "common": ["b"], "leftOnly": ["a"], "rightOnly": ["c"]
        })

    def test_missing_permissions_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_report({}, "example.apk", "abc")


if __name__ == "__main__":
    unittest.main()
