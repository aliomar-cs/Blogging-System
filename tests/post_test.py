import unittest
from datetime import datetime
from blogging.post import Post
import time


class PostTest(unittest.TestCase):
    """Unit tests for the Post class."""

    def setUp(self):
        """Initialize a Post before each test."""
        self.post = Post(1, "My Title", "My Content")

    def test_post_initialization(self):
        """Test that post initializes correctly."""
        self.assertEqual(self.post.code, 1)
        self.assertEqual(self.post.title, "My Title")
        self.assertEqual(self.post.text, "My Content")
        self.assertIsInstance(self.post.creationTime, datetime)
        self.assertIsInstance(self.post.updateTime, datetime)

    def test_str_and_repr(self):
        """Test string representations."""
        self.assertIn("[1]", str(self.post))
        self.assertIn("Post(", repr(self.post))

    def test_equality_true_and_false(self):
        """Test equality between identical and different posts."""
        p2 = Post(1, "My Title", "My Content")
        p3 = Post(2, "Different", "Something else")
        self.assertTrue(self.post == p2)
        self.assertFalse(self.post == p3)

    def test_update_title_only(self):
        """Test updating only the title changes it."""
        old_time = self.post.updateTime
        # Delay to ensure time difference
        time.sleep(0.1)
        result = self.post.update("New Title", None)
        self.assertTrue(result)
        self.assertEqual(self.post.title, "New Title")
        self.assertNotEqual(self.post.updateTime, old_time)

    def test_update_text_only(self):
        """Test updating only the text changes it."""
        old_time = self.post.updateTime
        # Delay to ensure time difference
        time.sleep(0.1)
        result = self.post.update(None, "New text content")
        self.assertTrue(result)
        self.assertEqual(self.post.text, "New text content")
        self.assertNotEqual(self.post.updateTime, old_time)

    def test_update_both(self):
        """Test updating both title and text."""
        result = self.post.update("T2", "C2")
        self.assertTrue(result)
        self.assertEqual(self.post.title, "T2")
        self.assertEqual(self.post.text, "C2")

    def test_update_none(self):
        """Test updating with None values returns False."""
        result = self.post.update(None, None)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
