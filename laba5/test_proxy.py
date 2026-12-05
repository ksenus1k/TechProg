import unittest
from unittest.mock import Mock
from proxy import SaveProxy, SaveStorage

class TestSaveProxy(unittest.TestCase):
    def test_loads_storage_only_once_and_uses_cache(self):
        storage = Mock(spec=SaveStorage)
        saved_data = {"name": "Артур", "gold": 100}
        storage.load.return_value = saved_data
        proxy = SaveProxy(storage)
        first_result = proxy.load()
        second_result = proxy.load()
        self.assertEqual(first_result, saved_data)
        self.assertEqual(second_result, saved_data)
        storage.load.assert_called_once_with()

    def test_save_forwards_data_and_updates_cache(self):
        storage = Mock(spec=SaveStorage)
        proxy = SaveProxy(storage)
        data = {"name": "Артур", "gold": 100}
        proxy.save(data)
        storage.save.assert_called_once_with(data)
        self.assertEqual(proxy.load(), data)
        storage.load.assert_not_called()

    def test_cache_returns_copy_of_data(self):
        storage = Mock(spec=SaveStorage)
        storage.load.return_value = {"gold": 100}
        proxy = SaveProxy(storage)
        first_result = proxy.load()
        first_result["gold"] = 999
        second_result = proxy.load()
        self.assertEqual(second_result["gold"], 100)
        storage.load.assert_called_once_with()

if __name__ == "__main__":
    unittest.main()
