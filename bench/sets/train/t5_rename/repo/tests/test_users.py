import unittest
from app.users import get_user


class UsersTest(unittest.TestCase):
    def test_get(self):
        self.assertEqual(get_user(1)["name"], "Ada")


if __name__ == "__main__":
    unittest.main()
