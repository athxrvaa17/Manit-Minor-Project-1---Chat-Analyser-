import io
import unittest
from contextlib import redirect_stdout

import functions


class GenerateDataFrameTests(unittest.TestCase):
    def test_parses_bracketed_timestamps_and_multiline_messages(self):
        chat = (
            "Messages and calls are end-to-end encrypted.\n"
            "[8/17/26, 2:18:48 PM] - Alice: Hi 👋\n"
            "continued message\n"
            "[8/17/26, 2:19:00 PM] Bob: The export omits the dash for messages\n"
            "[8/17/26, 2:20:00 PM] - +91 12345 created the group\n"
        ).encode("utf-8")

        result = functions.generateDataFrame(io.BytesIO(chat))

        self.assertEqual(len(result), 3)
        self.assertEqual(result.iloc[0]["Date"], "8/17/26")
        self.assertEqual(result.iloc[0]["Time(U)"], "2:18:48 PM")
        self.assertEqual(result.iloc[0]["User"], "Alice")
        self.assertEqual(result.iloc[0]["Message"], "Hi 👋 continued message")
        self.assertEqual(result.iloc[1]["User"], "Bob")
        self.assertEqual(result.iloc[2]["User"], "Notifications")

    def test_accepts_utf8_bom_and_existing_unbracketed_format(self):
        chat = "\ufeff8/17/26, 2:18 PM - Alice: Hello".encode("utf-8")

        result = functions.generateDataFrame(io.BytesIO(chat))

        self.assertEqual(result.iloc[0]["Time(U)"], "2:18 PM")
        self.assertEqual(result.iloc[0]["Message"], "Hello")

    def test_rejects_invalid_utf8_with_actionable_error(self):
        with self.assertRaisesRegex(ValueError, "not valid UTF-8"):
            functions.generateDataFrame(io.BytesIO(b"chat text \x90"))

    def test_counts_media_and_deleted_messages_without_trailing_spaces(self):
        messages = functions.pd.DataFrame(
            {
                "Message": [
                    "<Media omitted>",
                    "This message was deleted",
                    "Ordinary message",
                ],
                "User": ["Alice", "Alice", "Alice"],
            }
        )

        with redirect_stdout(io.StringIO()):
            result = functions.getStats(messages)

        self.assertEqual(result[1:3], (1, 1))
        self.assertEqual(result[-1], 1)


if __name__ == "__main__":
    unittest.main()
