import unittest

from updater.version import is_newer


class IsNewerTest(unittest.TestCase):
    def test_patch_minor_major(self):
        self.assertTrue(is_newer("1.9.3", "1.9.2"))
        self.assertTrue(is_newer("1.10.0", "1.9.3"))
        self.assertTrue(is_newer("2.0.0", "1.99.99"))

    def test_older_or_equal(self):
        self.assertFalse(is_newer("1.9.2", "1.9.3"))
        self.assertFalse(is_newer("1.9.3", "1.10.0"))
        self.assertFalse(is_newer("1.9.3", "1.9.3"))

    def test_double_digit_components_compare_numerically(self):
        self.assertTrue(is_newer("1.9.10", "1.9.9"))
        self.assertTrue(is_newer("1.10.0", "1.9.10"))
        self.assertFalse(is_newer("1.9.10", "1.10.0"))

    def test_prerelease_is_older_than_its_release(self):
        self.assertTrue(is_newer("1.10.0", "1.10.0-rc.1"))
        self.assertFalse(is_newer("1.10.0-rc.1", "1.10.0"))

    def test_prerelease_is_newer_than_previous_release(self):
        self.assertTrue(is_newer("1.10.0-rc.1", "1.9.3"))

    def test_prerelease_ordering(self):
        self.assertTrue(is_newer("1.10.0-rc.2", "1.10.0-rc.1"))
        self.assertTrue(is_newer("1.10.0-rc.10", "1.10.0-rc.9"))
        self.assertTrue(is_newer("1.10.0-rc.1", "1.10.0-beta.3"))


if __name__ == "__main__":
    unittest.main()
