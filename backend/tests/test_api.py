import io
import os
import unittest
import zipfile
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.main import app


def sample_apk() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"sample manifest")
    return buffer.getvalue()


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


class FakeMobSF:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def post(self, path, **_kwargs):
        if path == "/api/v1/upload":
            return FakeResponse({"hash": "abc", "scan_type": "apk"})
        if path == "/api/v1/scan":
            return FakeResponse({"app_name": "Test", "permissions": {"android.permission.CAMERA": {}}})
        raise AssertionError(path)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_rejects_non_apk(self):
        response = self.client.post("/api/analyze", files={"file": ("notes.txt", b"hello")})
        self.assertEqual(response.status_code, 400)

    def test_rejects_invalid_archive(self):
        response = self.client.post("/api/analyze", files={"file": ("test.apk", b"hello")})
        self.assertEqual(response.status_code, 400)

    def test_upload_and_scan_normalizes_report(self):
        with patch.dict(os.environ, {"MOBSF_API_KEY": "test-key"}), patch("backend.app.main.httpx.AsyncClient", return_value=FakeMobSF()):
            response = self.client.post("/api/analyze", files={"file": ("test.apk", sample_apk())})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["permissions"][0]["title"], "카메라 사용")

    def test_compare_endpoint(self):
        response = self.client.post("/api/compare", json={
            "left": {"permissions": [{"name": "a"}, {"name": "b"}]},
            "right": {"permissions": [{"name": "b"}]},
        })
        self.assertEqual(response.json()["leftOnly"], ["a"])

    def test_chrome_extension_origin(self):
        origin = "chrome-extension://" + "a" * 32
        response = self.client.options("/api/analyze", headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], origin)


if __name__ == "__main__":
    unittest.main()
