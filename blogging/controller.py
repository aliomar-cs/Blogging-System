import hashlib 
from .blog import Blog
from .post import Post
from .configuration import Configuration
from .exception.invalid_login_exception import InvalidLoginException
from .exception.duplicate_login_exception import DuplicateLoginException
from .exception.invalid_logout_exception import InvalidLogoutException
from .exception.illegal_access_exception import IllegalAccessException
from .exception.illegal_operation_exception import IllegalOperationException
from .exception.no_current_blog_exception import NoCurrentBlogException
from .dao.blog_dao import BlogDAO
from .dao.blog_dao_json import BlogDAOJSON

class Controller:
	''' controller class that receives the system's operations '''

	def __init__(self):
		''' construct a controller class '''
		self.configuration = Configuration()
		self.autosave = self.configuration.__class__.autosave
		self.filename = self.configuration.__class__.users_file

		self.username = None
		self.password = None

		self.logged = False

		self.blogs = {}
		self.current_blog = None

		if self.autosave:
			self.users = self.load_users()
		else:
			self.users = \
			{"user":"8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92", \
			"ali":"6394ffec21517605c1b426d43e6fa7eb0cff606ded9c2956821c2c36bfee2810", \
			"kala":"e5268ad137eec951a48a5e5da52558c7727aaa537c8b308b5e403e6b434e036e"}

		self.blog_dao = BlogDAOJSON()


	def load_users(self):
		users = {}
		with open(self.filename, 'r') as file:
			for line in file:
				tokens = line.strip().split(',')
				users[tokens[0]] = tokens[1]
		return users

	def get_password_hash(self, password):
		encoded_password = password.encode('utf-8')     # Convert the password to bytes
		hash_object = hashlib.sha256(encoded_password)      # Choose a hashing algorithm (e.g., SHA-256)
		hex_dig = hash_object.hexdigest()       # Get the hexadecimal digest of the hashed password
		return hex_dig


	def login(self, username, password):
		''' user logs in the system '''
		if self.logged:
			raise DuplicateLoginException("Cannot login more than once in this system.")
		if self.users.get(username):
			password_hash = self.get_password_hash(password)
			if password_hash == self.users.get(username):
				self.username = username
				self.password = password
				self.logged = True
				return True
			else:
				raise InvalidLoginException("Invalid username or password.")
		else:
			raise InvalidLoginException("Invalid username or password.")

	def logout(self):
		''' user logs out from the system '''
		if not self.logged:
			raise InvalidLogoutException("Cannot logout without logging in first.")			
		else:
			self.username = None
			self.password = None
			self.logged = False
			self.current_blog = None
			return True

	def search_blog(self, id):
		''' user searches a blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		return self.blog_dao.search_blog(id)
		# return self.blogs.get(id)

	def create_blog(self, id, name, url, email):
		''' user creates a blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# blog already exists, do not create them
		if self.blog_dao.search_blog(id):
			raise IllegalOperationException("Illegal Operation: Cannot add a blog with an ID that is already registered.")

		# finally, create a new blog
		blog = Blog(id, name, url, email)
		self.blog_dao.create_blog(blog)
		# self.blogs[id] = blog
		return blog

	def retrieve_blogs(self, search_string):
		''' user retrieves the blogs that satisfy a search criterion '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# retrieved_blogs = []
		# for blog in self.blogs.values():
		# 	if search_string in blog.name:
		# 		retrieved_blogs.append(blog)
		return self.blog_dao.retrieve_blogs(search_string)

	def update_blog(self, original_id, id, name, url, email):
		''' user updates a blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# first, search the blog by key
		blog = self.search_blog(original_id)

		# blog does not exist, cannot update
		if not blog:
			raise IllegalOperationException("Illegal Operation: Cannot update an inexistent blog.")

		# blog is current blog, cannot update
		if self.current_blog:
			if blog == self.current_blog:
				raise IllegalOperationException("Illegal Operation: Cannot update the current blog, unset blog first.")

		# new id is used by existing blog, cannot update
		if original_id != id:
			if self.search_blog(id):
				raise IllegalOperationException("Illegal Operation: Cannot update a blog with a new ID that is already registered.")

		blog = Blog(id, name, url, email)
		return self.blog_dao.update_blog(original_id, blog)

			
	def delete_blog(self, id):
		''' user deletes a blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# first, search the blog by key
		blog = self.search_blog(id)

		# blog does not exist, cannot delete
		if not blog:
			raise IllegalOperationException("Illegal Operation: Cannot delete an inexistent blog.")

		# blog is current blog, cannot delete
		if self.current_blog:
			if blog == self.current_blog:
				raise IllegalOperationException("Illegal Operation: Cannot delete the current blog, unset blog first.")

		# blog exists, delete blog
		return self.blog_dao.delete_blog(id)

	def list_blogs(self):
		''' user lists all blogs '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		return self.blog_dao.list_blogs()

	def set_current_blog(self, id):
		''' user sets the current blog '''

		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# first, search the blog by key
		blog = self.search_blog(id)

		# blog does not exist
		if not blog:
			raise IllegalOperationException("Illegal Operation: Cannot set the current blog to an inexistent blog.")

		# blog exists, set them to be the current blog
		self.current_blog = blog


	def get_current_blog(self):
		''' get the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# return current blog
		return self.current_blog

	def unset_current_blog(self):
		''' unset the current blog '''

		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# unset current blog
		self.current_blog = None


	def search_post(self, code):
		''' user searches a post from the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		# search a new post with the given code and return it 
		return self.current_blog.search_post(code)

	def create_post(self, title, text):
		''' user creates a post in the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		# create a new post and return it
		return self.current_blog.create_post(title, text)

	def retrieve_posts(self, search_string):
		''' user retrieves the posts from the current blog
			that satisfy a search string '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		# return the found posts
		return self.current_blog.retrieve_posts(search_string)

	def update_post(self, code, new_title, new_text):
		''' user updates a post from the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		# update post
		return self.current_blog.update_post(code, new_title, new_text)

	def delete_post(self, code):
		''' user deletes a post from the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		# delete post
		return self.current_blog.delete_post(code)

	def list_posts(self):
		''' user lists all posts from the current blog '''
		# must be logged in to do operation
		if not self.logged:
			raise IllegalAccessException("Illegal Access: Must login first.")

		# there must be a valid current blog
		if not self.current_blog:
			raise NoCurrentBlogException("Cannot handle posts without setting a current blog first.")

		return self.current_blog.list_posts()
