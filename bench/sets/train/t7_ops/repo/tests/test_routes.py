import unittest
from svc import server


class RoutesTest(unittest.TestCase):
    def test_items(self):
        status, body = server.ROUTES["/items"](None)
        self.assertEqual(status, 200)


if __name__ == "__main__":
    unittest.main()
