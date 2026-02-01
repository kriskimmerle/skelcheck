"""Example tests for mypackage."""

import unittest
from mypackage import hello


class TestMyPackage(unittest.TestCase):
    """Test suite for mypackage."""

    def test_hello(self):
        """Test hello function."""
        self.assertEqual(hello(), "Hello from mypackage!")


if __name__ == "__main__":
    unittest.main()
