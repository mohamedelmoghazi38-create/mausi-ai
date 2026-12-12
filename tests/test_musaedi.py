# اختبارات بسيطة لمساعدي — بتشتغل من غير مفتاح API ومن غير إنترنت.
# التشغيل:  python -m unittest discover -s tests

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import musaedi


class TestHalls(unittest.TestCase):
    def test_find_existing_hall(self):
        hall = musaedi.find_hall("أخناتون")
        self.assertIsNotNone(hall)
        self.assertEqual(hall["capacity"], 600)

    def test_find_missing_hall(self):
        self.assertIsNone(musaedi.find_hall("قاعة مش موجودة"))

    def test_halls_for_guests_filters_and_sorts(self):
        suitable = musaedi.halls_for_guests(300)
        names = [hall["name"] for hall in suitable]
        self.assertEqual(names, ["إيزيس", "أخناتون"])

    def test_halls_for_too_many_guests(self):
        self.assertEqual(musaedi.halls_for_guests(5000), [])

    def test_describe_hall_mentions_capacity_and_price(self):
        text = musaedi.describe_hall(musaedi.find_hall("اللوتس"))
        self.assertIn("200", text)
        self.assertIn("42,500", text)


class TestLocalCommands(unittest.TestCase):
    def test_help_command(self):
        self.assertIn("القاعات", musaedi.handle_local_command("مساعدة"))

    def test_halls_command_lists_all(self):
        answer = musaedi.handle_local_command("القاعات")
        for hall in musaedi.HALLS:
            self.assertIn(hall["name"], answer)

    def test_capacity_command(self):
        answer = musaedi.handle_local_command("قاعات ل 500")
        self.assertIn("أخناتون", answer)
        self.assertNotIn("اللوتس", answer)

    def test_capacity_command_rejects_words(self):
        self.assertIn("بالأرقام", musaedi.handle_local_command("قاعات ل كتير"))

    def test_unknown_command_is_not_local(self):
        self.assertIsNone(musaedi.handle_local_command("إيه أخبارك؟"))


class TestHistory(unittest.TestCase):
    def test_save_and_load_roundtrip(self):
        history = musaedi.new_history()
        history.append({"role": "user", "content": "أهلاً"})
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "history.json")
            musaedi.save_history(history, path)
            self.assertEqual(musaedi.load_history(path), history)

    def test_missing_file_starts_new_history(self):
        history = musaedi.load_history("ملف-مش-موجود.json")
        self.assertEqual(history[0]["role"], "developer")

    def test_corrupted_file_starts_new_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "history.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("ده مش JSON")
            history = musaedi.load_history(path)
            self.assertEqual(history[0]["role"], "developer")


if __name__ == "__main__":
    unittest.main()
