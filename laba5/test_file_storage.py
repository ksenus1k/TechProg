import unittest
import tempfile
import os
from proxy import FileSaveStorage

class TestFileStorage(unittest.TestCase):
    def test_save_and_load_from_file(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "test_save.json"
            )

            data = {
                "name": "Артур",
                "gold": 150,
                "level": 2
            }

            storage = FileSaveStorage(filename)
            storage.save(data)
            new_storage = FileSaveStorage(filename)
            loaded_data = new_storage.load()
            self.assertEqual(loaded_data, data)
            self.assertIsNot(loaded_data, data)
            self.assertTrue(os.path.exists(filename))

    def test_missing_file_returns_none(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "missing.json"
            )
            storage = FileSaveStorage(filename)
            result = storage.load()
            self.assertIsNone(result)

if __name__ == "__main__":
    unittest.main()
