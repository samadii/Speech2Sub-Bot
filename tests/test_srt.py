import io
import unittest

from subtitles.srt import format_timestamp, write_cue


class SrtTests(unittest.TestCase):
    def test_timestamp_format(self):
        self.assertEqual(format_timestamp(1), "00:00:01,000")
        self.assertEqual(format_timestamp(61.234), "00:01:01,234")
        self.assertEqual(format_timestamp(3661.9996), "01:01:02,000")
        self.assertEqual(format_timestamp(90000.25), "25:00:00,250")

    def test_rejects_negative_timestamp(self):
        with self.assertRaises(ValueError):
            format_timestamp(-0.1)

    def test_writes_valid_cue(self):
        output = io.StringIO()
        write_cue(output, "Hello world", 1, 0.125, 2.5)
        self.assertEqual(
            output.getvalue(),
            "1\n00:00:00,125 --> 00:00:02,500\nHello world\n\n",
        )

    def test_skips_empty_text(self):
        output = io.StringIO()
        write_cue(output, "  ", 1, 0, 1)
        self.assertEqual(output.getvalue(), "")

    def test_rejects_reversed_range(self):
        with self.assertRaises(ValueError):
            write_cue(io.StringIO(), "x", 1, 2, 1)


if __name__ == "__main__":
    unittest.main()
