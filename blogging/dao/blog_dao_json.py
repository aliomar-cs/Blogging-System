import os
from blogging.configuration import Configuration
from blogging.dao.blog_dao import BlogDAO
from blogging.blog import Blog

from blogging.dao.blog_encoder import BlogEncoder
from blogging.dao.blog_decoder import BlogDecoder
from json import loads, dumps

class BlogDAOJSON(BlogDAO):

	def __init__(self):
		self.configuration = Configuration()
		self.autosave = self.configuration.__class__.autosave
		self.filename = self.configuration.__class__.blogs_file

		if self.autosave:

			self.blogs = {}
			try:
				with open(self.filename, 'r') as file:
					for blog_json in file:
						blog = loads(blog_json, cls=BlogDecoder)
						 
						self.blogs[blog.id] = blog
			except:
				pass
		else:
			self.blogs = {}

	def search_blog(self, key):
		return self.blogs.get(key)

	def create_blog(self, blog):
		self.blogs[blog.id] = blog

		# if persistence is set, save all blogs
		if self.autosave:
			with open(self.filename, 'w') as file:
				for key in self.blogs:
					blog_json = dumps(self.blogs[key], cls=BlogEncoder)
					file.write('%s\n' % (blog_json))

		return blog

	def retrieve_blogs(self, search_string):
		retrieved_blogs = []
		for blog in self.blogs.values():
			if search_string in blog.name:
				retrieved_blogs.append(blog)
		return retrieved_blogs

	def update_blog(self, key, blog):

		# treat different keys as a separate case
		if key != blog.id:
			self.blogs.pop(key)
		self.blogs[blog.id] = blog

		# if persistence is set, save all blogs
		if self.autosave:
			with open(self.filename, 'w') as file:
				for key in self.blogs:
					blog_json = dumps(self.blogs[key], cls=BlogEncoder)
					file.write('%s\n' % (blog_json))

		return True

	def delete_blog(self, key):
		# blog exists, delete blog
		self.blogs.pop(key)

		# if persistence is set, save all blogs
		if self.autosave:
			with open(self.filename, 'w') as file:
				for key in self.blogs:
					blog_json = dumps(self.blogs[key], cls=BlogEncoder)
					file.write('%s\n' % (blog_json))

		return True

	def list_blogs(self):
		blogs_list = []
		for blog in self.blogs.values():
			blogs_list.append(blog)
		return blogs_list
