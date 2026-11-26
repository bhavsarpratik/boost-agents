import unittest

from app.server import check_content_length
from app.uploads import TooLarge, UploadError, validate_upload

MB = 1024 * 1024


class UploadTest(unittest.TestCase):
    def test_accepts_normal_file(self):
        validate_upload("report.pdf", 2 * MB)

    def test_limit_is_50mb(self):
        validate_upload("scan.pdf", 50 * MB)
        with self.assertRaises(TooLarge):
            validate_upload("scan.pdf", 50 * MB + 1)

    def test_rejects_bad_extension(self):
        with self.assertRaises(UploadError):
            validate_upload("run.exe", 10)

    def test_request_cap(self):
        self.assertTrue(check_content_length(50 * MB + 4096))
        self.assertFalse(check_content_length(500 * MB))


if __name__ == "__main__":
    unittest.main()
