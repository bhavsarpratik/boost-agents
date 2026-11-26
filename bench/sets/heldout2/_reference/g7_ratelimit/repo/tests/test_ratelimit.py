import threading
import unittest

from api import ratelimit


class RateLimitTest(unittest.TestCase):
    def setUp(self):
        ratelimit.reset()

    def test_limit_per_minute(self):
        allowed = [ratelimit.allow("k", now=120.0 + i * 0.1) for i in range(100)]
        self.assertEqual(sum(allowed), ratelimit.LIMIT)

    def test_new_minute_resets(self):
        for _ in range(ratelimit.LIMIT):
            ratelimit.allow("k", now=60.0)
        self.assertFalse(ratelimit.allow("k", now=119.9))
        self.assertTrue(ratelimit.allow("k", now=120.0))

    def test_concurrent_requests(self):
        results = []

        def hit():
            for _ in range(50):
                results.append(ratelimit.allow("k", now=300.0))

        threads = [threading.Thread(target=hit) for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sum(results), ratelimit.LIMIT)


if __name__ == "__main__":
    unittest.main()
