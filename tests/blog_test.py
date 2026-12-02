import unittest
from blogging.blog import Blog
from blogging.post import Post


class BlogTest(unittest.TestCase):
    """Unit tests for the Blog class."""

    def setUp(self):
        """Initialize a blog instance before each test."""
        self.blog = Blog(1, "My Travel Blog", "travel_blog", "travel@example.com")

    def test_blog_initialization(self):
        """Test that a blog initializes correctly."""
        self.assertEqual(self.blog.id, 1)
        self.assertEqual(self.blog.name, "My Travel Blog")
        self.assertEqual(self.blog.url, "travel_blog")
        self.assertEqual(self.blog.email, "travel@example.com")
        self.assertEqual(len(self.blog.posts), 0)
        self.assertEqual(self.blog.post_count, 0)

    def test_blog_str_and_repr(self):
        """Test string representations of the blog."""
        self.assertIn("Blog:", str(self.blog))
        self.assertIn("Blog(", repr(self.blog))

    def test_blog_equality(self):
        """Test equality between blogs."""
        blog2 = Blog(1, "My Travel Blog", "travel_blog", "travel@example.com")
        blog3 = Blog(2, "Other", "other_blog", "other@example.com")
        self.assertTrue(self.blog == blog2)
        self.assertFalse(self.blog == blog3)

    def test_create_post(self):
        """Test creating posts increases count and stores correctly."""
        post1 = self.blog.create_post("Trip to Japan", "It was amazing!")
        self.assertIsInstance(post1, Post)
        self.assertEqual(len(self.blog.posts), 1)
        self.assertEqual(self.blog.post_count, 1)
        self.assertEqual(post1.title, "Trip to Japan")

    def test_search_post_found_and_not_found(self):
        """Test searching for existing and non-existing posts."""
        p1 = self.blog.create_post("Trip", "Text")
        found = self.blog.search_post(p1.code)
        self.assertEqual(found, p1)
        not_found = self.blog.search_post(99)
        self.assertIsNone(not_found)

    def test_retrieve_post(self):
        """Test retrieve_post works like search_post."""
        p1 = self.blog.create_post("Trip", "Text")
        self.assertEqual(self.blog.retrieve_post(p1.code), p1)
        self.assertIsNone(self.blog.retrieve_post(99))

    def test_update_post(self):
        """Test updating a post modifies title and content."""
        p1 = self.blog.create_post("Trip", "Old text")
        result = self.blog.update_post(p1.code, "New title", "New text")
        self.assertTrue(result)
        self.assertEqual(p1.title, "New title")
        self.assertEqual(p1.text, "New text")

    def test_update_post_invalid_id(self):
        """Test update_post returns False for invalid ID."""
        result = self.blog.update_post(999, "X", "Y")
        self.assertFalse(result)

    def test_delete_post(self):
        """Test deleting posts."""
        p1 = self.blog.create_post("Trip", "Text")
        deleted = self.blog.delete_post(p1.code)
        self.assertTrue(deleted)
        self.assertEqual(len(self.blog.posts), 0)

    def test_delete_post_invalid(self):
        """Test deleting non-existing post returns False."""
        self.assertFalse(self.blog.delete_post(123))

    def test_list_posts_order(self):
        """Test that list_posts returns posts in reverse order."""
        p1 = self.blog.create_post("A", "a")
        p2 = self.blog.create_post("B", "b")
        posts = self.blog.list_posts()
        self.assertEqual(posts[0], p2)
        self.assertEqual(posts[1], p1)


if __name__ == "__main__":
    unittest.main()
