import os
import datetime
from pickle import load, dump
from blogging.dao.post_dao import PostDAO
from blogging.post import Post
from blogging.configuration import Configuration

class PostDAOPickle(PostDAO):

	def __init__(self, blog):

		self.configuration = Configuration()
		self.autosave = self.configuration.__class__.autosave

		if self.autosave:
			try:
				records_path = self.configuration.__class__.records_path
				extension = self.configuration.__class__.records_extension
				filename = str(blog.id) + extension
				self.filename = os.path.join(records_path, filename)
				with open(self.filename, 'rb') as file:
					self.posts = load(file)
					blog.counter = self.posts[-1].code
			except:
				self.posts = []
		else:
			self.posts = []

	def search_post(self, key):
		for post in self.posts:
			if post.code == key:
				return post
		return None
 
	def create_post(self, post):
		self.posts.append(post)

		# if persistence is set, save all posts
		if self.autosave:
			with open(self.filename, 'wb') as file:
				dump(self.posts, file)

		return post

	def retrieve_posts(self, search_string):
		# retrieve existing posts
		retrieved_posts = []
		for post in self.posts:
			if search_string in post.title or search_string in post.text:
				retrieved_posts.append(post)
		return retrieved_posts
 
	def update_post(self, key, new_title, new_text):
		updated_post = None

		# first, search the post by code
		for post in self.posts:
			if post.code == key:
				updated_post = post
				break

		# post does not exist
		if not updated_post:
			return False

		# post exists, update it
		updated_post.update(new_title, new_text)

		# if persistence is set, save all posts
		if self.autosave:
			with open(self.filename, 'wb') as file:
				dump(self.posts, file)

		return True

	def delete_post(self, key):
		post_to_delete_index = -1

		# first, search the post by code
		for i in range(len(self.posts)):
			if self.posts[i].code == key:
				post_to_delete_index = i
				break

		# post does not exist
		if post_to_delete_index == -1:
			return False

		# post exists, delete post
		self.posts.pop(post_to_delete_index)

		# if persistence is set, save all posts
		if self.autosave:
			with open(self.filename, 'wb') as file:
				dump(self.posts, file)

		return True
 
	def list_posts(self):
 		# list existing posts
		posts_list = []
		for i in range(-1, -len(self.posts)-1, -1):
			posts_list.append(self.posts[i])
		return posts_list
