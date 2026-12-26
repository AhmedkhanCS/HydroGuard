import unittest
from hydroguard.checkpoint import run

class SliceTests(unittest.TestCase):
    def test_slice_is_available(self):
        self.assertEqual(run()["status"], "ready")

if __name__ == "__main__":
    unittest.main()
