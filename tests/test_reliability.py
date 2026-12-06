"""ShareDock recovery/download regressions with local, disposable data."""
import io
import os
import tempfile
import unittest
import zipfile
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

# Importing the app initializes its data directories; never touch a real profile.
_import_data = tempfile.TemporaryDirectory()
with patch.dict(os.environ, {"SHAREDOCK_DATA_DIR": _import_data.name}):
    import server


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.cleanup = ExitStack()
        self.addCleanup(self.cleanup.close)
        base = Path(self.cleanup.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.original = base / "original"
        self.original.mkdir()
        self.active = self.original
        self.cleanup.enter_context(patch.object(server, "get_share_dir", side_effect=lambda: self.active))
        self.cleanup.enter_context(patch.object(server, "TRASH_DIR", base / "legacy"))
        self.cleanup.enter_context(patch.object(server, "TRASH_ROOTS_PATH", base / "roots.json"))
        self.cleanup.enter_context(patch.object(server, "_get_config_cached", return_value=server._default_config()))
        self.client = TestClient(server.app, client=("127.0.0.1", 50000), base_url="http://127.0.0.1:8080")
        self.headers = {"X-ShareDock-Token": server.CSRF_TOKEN}

    def delete(self, name):
        return self.client.post("/api/delete", json={"path": name}, headers=self.headers)

    def test_metadata_write_error_preserves_original_bytes(self):
        file = self.active / "notes.txt"
        file.write_bytes(b"do not lose")
        original_writer = server._atomic_write_json
        def fail_metadata(path, value):
            if path.name == "meta.json":
                raise OSError("simulated metadata disk error")
            original_writer(path, value)
        with patch.object(server, "_atomic_write_json", side_effect=fail_metadata):
            result = self.delete(file.name)
        self.assertEqual(result.status_code, 400)
        self.assertEqual(file.read_bytes(), b"do not lose")
        self.assertEqual(self.client.get("/api/trash").json(), {"items": []})

    def test_original_trash_remains_visible_and_restores_to_original_root(self):
        old_file = self.original / "notes.txt"
        old_file.write_bytes(b"recover these bytes")
        deleted = self.delete(old_file.name)
        self.assertEqual(deleted.status_code, 200)
        tid = deleted.json()["trash_id"]
        self.assertFalse(old_file.exists())
        self.active = self.original.with_name("new-active")
        self.active.mkdir()
        listed = self.client.get("/api/trash")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["items"][0]["share_dir"], str(self.original))
        result = self.client.post("/api/trash/restore", json={"trash_id": tid}, headers=self.headers)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(old_file.read_bytes(), b"recover these bytes")
        self.assertFalse((self.active / old_file.name).exists())
        self.assertEqual(self.client.get("/api/trash").json(), {"items": []})

    def test_restore_preserves_an_existing_file(self):
        file = self.active / "notes.txt"
        file.write_bytes(b"old")
        tid = self.delete(file.name).json()["trash_id"]
        file.write_bytes(b"new")
        result = self.client.post("/api/trash/restore", json={"trash_id": tid}, headers=self.headers)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(file.read_bytes(), b"new")
        self.assertEqual((self.active / result.json()["name"]).read_bytes(), b"old")

    def test_missing_zip_entry_fails_instead_of_filling_with_zeros(self):
        path = self.active / "missing.txt"
        entry = {"status": "streaming", "sent_bytes": 0, "files_done": 0}
        stream = server._build_zipstream_from_entries([(path, "missing.txt", 10)], entry)
        with self.assertRaises(server._ZipSourceChangedError):
            b"".join(server._coalesce_zip_stream(stream, progress_entry=entry))
        self.assertEqual(entry["status"], "failed")
        self.assertEqual(entry["files_done"], 0)

    def test_shortened_zip_entry_is_not_completed(self):
        path = self.active / "short.txt"
        path.write_bytes(b"abc")
        with self.assertRaises(server._ZipSourceChangedError):
            b"".join(server._iter_file_safe(path, expected_size=5))

    def test_folder_zip_delivers_original_bytes_for_regular_files(self):
        folder = self.active / "batch"
        folder.mkdir()
        (folder / "hello.txt").write_bytes(b"real bytes")
        (folder / "empty.txt").write_bytes(b"")
        response = self.client.get("/api/download", params={"path": "batch"})
        self.assertEqual(response.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            self.assertEqual(z.read("batch/hello.txt"), b"real bytes")
            self.assertEqual(z.read("batch/empty.txt"), b"")
            self.assertIsNone(z.testzip())

    def test_valid_same_instance_short_link_download(self):
        (self.active / "hello.txt").write_bytes(b"share me")
        with patch.object(server, "_share_links", server.OrderedDict()):
            link = self.client.post("/api/share-link", json={"path": "hello.txt"}, headers=self.headers)
            self.assertEqual(link.status_code, 200)
            result = self.client.get(link.json()["url_path"])
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.content, b"share me")


if __name__ == "__main__":
    unittest.main()
