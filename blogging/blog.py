import datetime
from .post import Post
from .dao.post_dao import PostDAO
from .dao.post_dao_pickle import PostDAOPickle

class Blog():
	''' class that represents a blog '''

	def __init__(self, id, name, url, email):
		''' construct a blog '''
		self.counter = 0

		self.id = id
		self.name = name
		self.url = url
		self.email = email

		self.post_dao = PostDAOPickle(self)

	def __eq__(self, other):
		''' checks whether this blog is the same as other blog '''
		return self.id == other.id and self.name == other.name and self.url == other.url and self.email == other.email

	def __str__(self):
		''' converts the blog object to a string representation '''
		return str(self.id) + "; " + self.name + "; " + self.url + "; " + self.email

	def __repr__(self):
		''' converts the blog object to a string representation for debugging '''
		return "Blog(%r, %r, %r, %r)" % (self.id, self.name, self.url, self.email)

	def search_post(self, key):
		''' delegates post search to PostDAO '''
		return self.post_dao.search_post(key)

	def create_post(self, title, text):
		''' create a post in the blog '''
		self.counter += 1
		new_post = Post(self.counter, title, text)
		return self.post_dao.create_post(new_post)

	def retrieve_posts(self, search_string):
		''' delegates post retrieval to PostDAO '''
		return self.post_dao.retrieve_posts(search_string)

	def update_post(self, code, new_title, new_text):
		''' delegates post update to PostDAO '''
		return self.post_dao.update_post(code, new_title, new_text)

	def delete_post(self, code):
		''' delegates post deletion to PostDAO '''
		return self.post_dao.delete_post(code)

	def list_posts(self):
		''' delegates post listing to PostDAO '''
		return self.post_dao.list_posts()
