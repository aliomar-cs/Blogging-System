import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QTableView,
    QPlainTextEdit,
)

from ..configuration import Configuration
from ..controller import Controller
from ..exception.invalid_login_exception import InvalidLoginException
from ..exception.duplicate_login_exception import DuplicateLoginException
from ..exception.invalid_logout_exception import InvalidLogoutException
from ..exception.illegal_access_exception import IllegalAccessException
from ..exception.illegal_operation_exception import IllegalOperationException
from ..exception.no_current_blog_exception import NoCurrentBlogException


class BloggingGUI(QMainWindow):
    """
    Single-window GUI for the blogging system. Login screen, main menu,
    blog operations, post operations all handled in the GUI in a user-friendly way.
    """

    def __init__(self):
        super().__init__()

        # ensure persistence is on
        self.configuration = Configuration()
        self.configuration.__class__.autosave = True

        self.controller = Controller()

        # base window setup
        self.setWindowTitle("Blogging System GUI")
        self.setGeometry(200, 200, 800, 600)

        self.container = QWidget()
        self.layout = QVBoxLayout()
        self.container.setLayout(self.layout)
        self.setCentralWidget(self.container)

        # widgets we reuse in some screens
        self.blogs_table = None   # Table widget for blog lists
        self.posts_text = None    # Text widget for post content

        # start with login screen
        self.authentication_menu()

    # Helpers functions
    def clear_layout(self):
        """Remove all widgets from the main layout."""
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def add_back_button(self, callback, text="Back"):
        """Add a back button at the bottom of the current screen."""
        back_btn = QPushButton(text)
        back_btn.clicked.connect(callback)
        self.layout.addWidget(back_btn)

    # Easier way of reporting messages
    def show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_blogs_table(self, blogs):
        """Display blogs in a QTableView"""
        self.blogs_table = QTableView()

        # Create model with 4 columns (ID, Name, URL, Email)
        model = QStandardItemModel(len(blogs), 4)
        model.setHorizontalHeaderLabels(["ID", "Name", "URL", "Email"])

        # Populate the table with blog data
        for row, blog in enumerate(blogs):
            model.setItem(row, 0, QStandardItem(str(blog.id)))
            model.setItem(row, 1, QStandardItem(blog.name))
            model.setItem(row, 2, QStandardItem(blog.url))
            model.setItem(row, 3, QStandardItem(blog.email))

        self.blogs_table.setModel(model)
        self.blogs_table.resizeColumnsToContents()

        self.layout.addWidget(self.blogs_table)

    # Authentication Window
    def authentication_menu(self):
        """Login Window"""
        self.clear_layout()

        # Title setup
        title = QLabel("Login to Blogging System")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = title.font()
        font.setBold(True)
        font.setPointSize(13)
        title.setFont(font)

        # Username and password input boxes
        self.username_box = QLineEdit()
        self.username_box.setPlaceholderText("Username")

        self.password_box = QLineEdit()
        self.password_box.setPlaceholderText("Password")
        self.password_box.setEchoMode(QLineEdit.EchoMode.Password)

        # buttons for login and quit
        login_button = QPushButton("Login")
        quit_button = QPushButton("Quit")

        login_button.clicked.connect(self.process_login)
        quit_button.clicked.connect(QApplication.instance().quit)

        # add everything to the main layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.username_box)
        self.layout.addWidget(self.password_box)
        self.layout.addWidget(login_button)
        self.layout.addWidget(quit_button)


        self.resize(400, 250)

    def process_login(self):
        """Validate login and move to main menu if successful."""
        username = self.username_box.text().strip()
        password = self.password_box.text()

        # Both fields are required
        if not username or not password:
            self.show_warning("Login Failed", "Please enter both username and password.")
            return

        try:
            self.controller.login(username, password)
            self.show_info("Login Successful", "You have logged in successfully.")
            self.main_menu()
        except DuplicateLoginException:
            self.show_warning("Login Failed", "You are already logged in.")
            self.main_menu()
        except InvalidLoginException:
            self.show_warning("Login Failed", "Invalid username or password.")
            self.username_box.clear()
            self.password_box.clear()

    # Main menu Window
    def main_menu(self):
        """Main menu for all CRUD operations on blogs."""
        self.clear_layout()
        
        self.resize(900, 500)   
        self.layout.setSpacing(12)
        self.layout.setContentsMargins(60, 40, 60, 40)

        title = QLabel("Blogging System - Main Menu")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = title.font()
        font.setBold(True)
        font.setPointSize(13)
        title.setFont(font)

        self.layout.addWidget(title)

        # Every blog operation button
        btn_create = QPushButton("Create Blog")
        btn_search = QPushButton("Search Blog by ID")
        btn_retrieve = QPushButton("Retrieve Blogs by Name")
        btn_update = QPushButton("Update Blog")
        btn_delete = QPushButton("Delete Blog")
        btn_list = QPushButton("List All Blogs")
        btn_edit = QPushButton("Start Editing Blog (Posts Menu)")
        btn_logout = QPushButton("Logout")

        # Connect buttons to their respective functions
        btn_create.clicked.connect(self.create_blog_screen)
        btn_search.clicked.connect(self.search_blog_screen)
        btn_retrieve.clicked.connect(self.retrieve_blogs_screen)
        btn_update.clicked.connect(self.update_blog_screen)
        btn_delete.clicked.connect(self.delete_blog_screen)
        btn_list.clicked.connect(self.list_blogs_screen)
        btn_edit.clicked.connect(self.start_editing_blog_screen)
        btn_logout.clicked.connect(self.logout)

        # Add buttons to the layout
        self.layout.addWidget(btn_create)
        self.layout.addWidget(btn_search)
        self.layout.addWidget(btn_retrieve)
        self.layout.addWidget(btn_update)
        self.layout.addWidget(btn_delete)
        self.layout.addWidget(btn_list)
        self.layout.addWidget(btn_edit)
        self.layout.addWidget(btn_logout)

    def logout(self):
        """ Logout current user and return to authentication menu."""
        try:
            self.controller.logout()
            self.show_info("Logged Out", "You have been logged out.")
        except InvalidLogoutException:
            self.show_warning("Warning", "You were already logged out.")
        self.authentication_menu()

    # Blog CRUD functions
    def create_blog_screen(self):
        """Screen to create a new blog."""
        self.clear_layout()

        title = QLabel("Create New Blog")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.blog_id_edit = QLineEdit()
        self.blog_id_edit.setPlaceholderText("Blog ID (integer)")

        self.blog_name_edit = QLineEdit()
        self.blog_name_edit.setPlaceholderText("Blog name")

        self.blog_url_edit = QLineEdit()
        self.blog_url_edit.setPlaceholderText("Blog URL")

        self.blog_email_edit = QLineEdit()
        self.blog_email_edit.setPlaceholderText("Blog email")

        submit_btn = QPushButton("Create")
        submit_btn.clicked.connect(self.create_blog_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.blog_id_edit)
        self.layout.addWidget(self.blog_name_edit)
        self.layout.addWidget(self.blog_url_edit)
        self.layout.addWidget(self.blog_email_edit)
        self.layout.addWidget(submit_btn)

        self.add_back_button(self.main_menu)

    def create_blog_submit(self):
        """Validate input and create a new blog."""
        id_text = self.blog_id_edit.text().strip()
        if not id_text:
            self.show_warning("Input Error", "Blog ID is required.")
            return
        
        # Convert ID to integer
        try:
            blog_id = int(id_text)
        except ValueError:
            self.show_warning("Input Error", "Blog ID must be an integer.")
            return

        # Get other fields
        name = self.blog_name_edit.text().strip()
        url = self.blog_url_edit.text().strip()
        email = self.blog_email_edit.text().strip()

        # All fields are required
        if not name or not url or not email:
            self.show_warning("Input Error", "All fields are required.")
            return

        # Try to create the blog
        try:
            self.controller.create_blog(blog_id, name, url, email)
            self.show_info("Success", "Blog added to the system.")
            self.main_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except IllegalOperationException:
            self.show_error(
                "Error",
                f"There is already a blog registered with ID {blog_id}.",
            )

    def search_blog_screen(self):
        """Screen to search for a blog by its ID."""
        self.clear_layout()

        title = QLabel("Search Blog by ID")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.search_blog_id_edit = QLineEdit()
        self.search_blog_id_edit.setPlaceholderText("Blog ID (integer)")

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_blog_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.search_blog_id_edit)
        self.layout.addWidget(search_btn)

        self.add_back_button(self.main_menu)

    def search_blog_submit(self):
        """Search for a blog by its ID and display its details."""
        id_text = self.search_blog_id_edit.text().strip()
        if not id_text:
            self.show_warning("Input Error", "Blog ID is required.")
            return

        # Convert ID to integer
        try:
            blog_id = int(id_text)
        except ValueError:
            self.show_warning("Input Error", "Blog ID must be an integer.")
            return

        # Try to search for the blog
        try:
            blog = self.controller.search_blog(blog_id)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return

        # Display the blog details if found
        if blog:
            msg = (
                f"ID: {blog.id}\n"
                f"Name: {blog.name}\n"
                f"URL: {blog.url}\n"
                f"Email: {blog.email}"
            )
            self.show_info("Blog Found", msg)
        else:
            self.show_info("Not Found", "No blog registered with this ID.")

    def retrieve_blogs_screen(self):
        """Screen to retrieve blogs by name."""
        self.clear_layout()

        title = QLabel("Retrieve Blogs by Name")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.retrieve_name_edit = QLineEdit()
        self.retrieve_name_edit.setPlaceholderText("Search string in blog name")

        retrieve_btn = QPushButton("Retrieve")
        retrieve_btn.clicked.connect(self.retrieve_blogs_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.retrieve_name_edit)
        self.layout.addWidget(retrieve_btn)

        self.add_back_button(self.main_menu)

    def retrieve_blogs_submit(self):
        """Retrieve all blogs"""
        search_string = self.retrieve_name_edit.text().strip()

        try:
            blogs = self.controller.retrieve_blogs(search_string)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return

        if blogs:
            self.show_blogs_table(blogs)
        else:
            self.show_info("No Blogs", "No blogs found with that search string.")

    def update_blog_screen(self):
        """Screen to update an existing blog's data."""
        self.clear_layout()

        title = QLabel("Update Blog")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Input fields
        self.update_original_id_edit = QLineEdit()
        self.update_original_id_edit.setPlaceholderText("Original Blog ID (integer)")

        self.update_new_id_edit = QLineEdit()
        self.update_new_id_edit.setPlaceholderText("New Blog ID (integer)")

        self.update_name_edit = QLineEdit()
        self.update_name_edit.setPlaceholderText("New blog name")

        self.update_url_edit = QLineEdit()
        self.update_url_edit.setPlaceholderText("New blog URL")

        self.update_email_edit = QLineEdit()
        self.update_email_edit.setPlaceholderText("New blog email")

        submit_btn = QPushButton("Update")
        submit_btn.clicked.connect(self.update_blog_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.update_original_id_edit)
        self.layout.addWidget(self.update_new_id_edit)
        self.layout.addWidget(self.update_name_edit)
        self.layout.addWidget(self.update_url_edit)
        self.layout.addWidget(self.update_email_edit)
        self.layout.addWidget(submit_btn)

        self.add_back_button(self.main_menu)

    def update_blog_submit(self):
        """Validate input and update the blog data."""
        orig_text = self.update_original_id_edit.text().strip()
        new_id_text = self.update_new_id_edit.text().strip()
        name = self.update_name_edit.text().strip()
        url = self.update_url_edit.text().strip()
        email = self.update_email_edit.text().strip()

        # Validate input
        if not orig_text or not new_id_text or not name or not url or not email:
            self.show_warning("Input Error", "All fields are required.")
            return

        # Convert IDs to integers
        try:
            original_id = int(orig_text)
            new_id = int(new_id_text)
        except ValueError:
            self.show_warning("Input Error", "IDs must be integers.")
            return

        # Try to update the blog
        try:
            self.controller.update_blog(original_id, new_id, name, url, email)
            self.show_info("Success", "Blog data updated.")
            self.main_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except IllegalOperationException:
            if self.controller.current_blog and self.controller.current_blog.id == original_id:
                self.show_error(
                    "Error",
                    "Cannot change the current blog data. Finish blog editing first.",
                )
            else:
                self.show_error(
                    "Error",
                    "Cannot change blog data to a new ID that is already registered.",
                )

    def delete_blog_screen(self):
        """Screen to delete a blog by its ID."""
        self.clear_layout()

        title = QLabel("Delete Blog")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.delete_blog_id_edit = QLineEdit()
        self.delete_blog_id_edit.setPlaceholderText("Blog ID (integer)")

        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(self.delete_blog_submit)

        self.layout.addWidget(title)
        self.layout.addWidget(self.delete_blog_id_edit)
        self.layout.addWidget(delete_btn)

        self.add_back_button(self.main_menu)

    def delete_blog_submit(self):
        """Delete a blog by its ID."""
        id_text = self.delete_blog_id_edit.text().strip()
        if not id_text:
            self.show_warning("Input Error", "Blog ID is required.")
            return

        # Convert ID to integer
        try:
            blog_id = int(id_text)
        except ValueError:
            self.show_warning("Input Error", "Blog ID must be an integer.")
            return
        
        # Search for the blog first
        try:
            blog = self.controller.search_blog(blog_id)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return

        # Confirm deletion
        if not blog:
            self.show_info("Not Found", "There is no blog registered with this ID.")
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete blog '{blog.name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self.controller.delete_blog(blog_id)
            self.show_info("Success", "Blog removed from the system.")
            self.main_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except IllegalOperationException:
            if self.controller.current_blog and self.controller.current_blog.id == blog_id:
                self.show_error(
                    "Error",
                    "Cannot remove the current blog. Finish blog editing first.",
                )
            else:
                self.show_error(
                    "Error",
                    "Cannot remove a blog that is not registered in the system.",
                )

    def list_blogs_screen(self):
        """Screen to list all blogs in a table."""
        self.clear_layout()

        title = QLabel("List All Blogs")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(title)

        try:
            blogs = self.controller.list_blogs()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return

        if blogs:
            self.show_blogs_table(blogs)
        else:
            self.show_info("No Blogs", "No blogs registered in the system.")

        self.add_back_button(self.main_menu)

    def start_editing_blog_screen(self):
        """Screen to set the current blog for post operations."""
        self.clear_layout()

        title = QLabel("Start Editing Blog (Set Current Blog)")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.edit_blog_id_edit = QLineEdit()
        self.edit_blog_id_edit.setPlaceholderText("Blog ID (integer)")

        start_btn = QPushButton("Set Current Blog")
        start_btn.clicked.connect(self.start_editing_blog_submit)

        self.layout.addWidget(title)
        self.layout.addWidget(self.edit_blog_id_edit)
        self.layout.addWidget(start_btn)

        self.add_back_button(self.main_menu)

    def start_editing_blog_submit(self):
        """Set the current blog by its ID."""
        id_text = self.edit_blog_id_edit.text().strip()
        if not id_text:
            self.show_warning("Input Error", "Blog ID is required.")
            return

        try:
            blog_id = int(id_text)
        except ValueError:
            self.show_warning("Input Error", "Blog ID must be an integer.")
            return

        try:
            self.controller.set_current_blog(blog_id)
            current_blog = self.controller.get_current_blog()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return
        except IllegalOperationException:
            self.show_error("Error", "There is no blog registered with this ID.")
            return

        if current_blog:
            self.show_info("Current Blog Set", f"Now editing blog: {current_blog.name}")
            self.blog_menu()
        else:
            self.show_error("Error", "Failed to set current blog.")

    # Blog Menu to edit posts inside the current blog
    def blog_menu(self):
        """Menu of operations on posts for the current blog."""
        self.clear_layout()

        # Get current blog name
        try:
            current = self.controller.get_current_blog()
            blog_name = current.name if current else "(no current blog)"
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return

        title = QLabel(f"Post Menu - Current Blog: {blog_name}")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(title)

        # Buttons for post operations
        btn_create_post = QPushButton("Create New Post")
        btn_search_post = QPushButton("Search Post by Code")
        btn_retrieve_posts = QPushButton("Retrieve Posts by Text")
        btn_update_post = QPushButton("Update Post")
        btn_delete_post = QPushButton("Delete Post")
        btn_list_posts = QPushButton("List All Posts")
        btn_finish = QPushButton("Finish Editing Blog (Unset Current Blog)")

        # Connect buttons to their respective functions
        btn_create_post.clicked.connect(self.create_post_screen)
        btn_search_post.clicked.connect(self.search_post_screen)
        btn_retrieve_posts.clicked.connect(self.retrieve_posts_screen)
        btn_update_post.clicked.connect(self.update_post_screen)
        btn_delete_post.clicked.connect(self.delete_post_screen)
        btn_list_posts.clicked.connect(self.list_posts_screen)
        btn_finish.clicked.connect(self.finish_editing_blog)

        # Add buttons to the layout
        self.layout.addWidget(btn_create_post)
        self.layout.addWidget(btn_search_post)
        self.layout.addWidget(btn_retrieve_posts)
        self.layout.addWidget(btn_update_post)
        self.layout.addWidget(btn_delete_post)
        self.layout.addWidget(btn_list_posts)
        self.layout.addWidget(btn_finish)

    def finish_editing_blog(self):
        """Unset the current blog and return to main menu."""
        try:
            self.controller.unset_current_blog()
            self.show_info("Done", "Stopped editing current blog.")
            self.main_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()

    # Post CRUD functions
    def create_post_screen(self):
        """Screen to create a new post in the current blog."""
        self.clear_layout()

        title = QLabel("Create New Post")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.post_title_edit = QLineEdit()
        self.post_title_edit.setPlaceholderText("Post title")

        self.post_text_edit = QPlainTextEdit()
        self.post_text_edit.setPlaceholderText("Post text")

        submit_btn = QPushButton("Create")
        submit_btn.clicked.connect(self.create_post_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.post_title_edit)
        self.layout.addWidget(self.post_text_edit)
        self.layout.addWidget(submit_btn)

        self.add_back_button(self.blog_menu)

    def create_post_submit(self):
        """Create a new post in the current blog."""
        title = self.post_title_edit.text().strip()
        text = self.post_text_edit.toPlainText().strip()

        # Both fields are required
        if not title or not text:
            self.show_warning("Input Error", "Both title and text are required.")
            return
        
        # Try to create the post
        try:
            self.controller.create_post(title, text)
            self.show_info("Success", "Post created.")
            self.blog_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()

    def search_post_screen(self):
        """Screen to search for a post by its code."""
        self.clear_layout()

        title = QLabel("Search Post by Code")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.search_post_code_edit = QLineEdit()
        self.search_post_code_edit.setPlaceholderText("Post code (integer)")

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_post_submit)
        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.search_post_code_edit)
        self.layout.addWidget(search_btn)

        self.add_back_button(self.blog_menu)

    def search_post_submit(self):
        """Search for a post by its code and display its details."""
        code_text = self.search_post_code_edit.text().strip()
        # Validate input
        if not code_text:
            self.show_warning("Input Error", "Post code is required.")
            return
        
        # Convert code to integer
        try:
            code = int(code_text)
        except ValueError:
            self.show_warning("Input Error", "Post code must be an integer.")
            return
        
        # Try to search for the post
        try:
            post = self.controller.search_post(code)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()
            return
        
        # Display the post details if found
        if post:
            msg = f"Code: {post.code}\nTitle: {post.title}\n\n{post.text}"
            self.show_info("Post Found", msg)
        else:
            self.show_info("Not Found", "There is no post with this code.")

    def retrieve_posts_screen(self):
        """Screen to retrieve posts by text search."""
        self.clear_layout()

        title = QLabel("Retrieve Posts by Text")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.retrieve_post_string_edit = QLineEdit()
        self.retrieve_post_string_edit.setPlaceholderText("Search string in post title/text")

        retrieve_btn = QPushButton("Retrieve")
        retrieve_btn.clicked.connect(self.retrieve_posts_submit)

        self.posts_text = QPlainTextEdit()
        self.posts_text.setReadOnly(True)

        self.layout.addWidget(title)
        self.layout.addWidget(self.retrieve_post_string_edit)
        self.layout.addWidget(retrieve_btn)
        self.layout.addWidget(self.posts_text)

        self.add_back_button(self.blog_menu)

    def retrieve_posts_submit(self):
        """Retrieve posts matching the search string."""
        search_string = self.retrieve_post_string_edit.text().strip()
        
        # Try to retrieve posts
        try:
            posts = self.controller.retrieve_posts(search_string)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()
            return
        
        # Display the posts if found
        if posts:
            lines = []
            for post in posts:
                lines.append(f"Code: {post.code}")
                lines.append(f"Title: {post.title}")
                lines.append(post.text)
                lines.append("-" * 40)
            self.posts_text.setPlainText("\n".join(lines))
        else:
            self.posts_text.setPlainText("No posts found with that search string.")

    def update_post_screen(self):
        """Screen to update an existing post."""
        self.clear_layout()

        title = QLabel("Update Post")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.update_post_code_edit = QLineEdit()
        self.update_post_code_edit.setPlaceholderText("Post code (integer)")

        self.new_post_title_edit = QLineEdit()
        self.new_post_title_edit.setPlaceholderText("New post title")

        self.new_post_text_edit = QPlainTextEdit()
        self.new_post_text_edit.setPlaceholderText("New post text")

        submit_btn = QPushButton("Update")
        submit_btn.clicked.connect(self.update_post_submit)

        self.layout.addWidget(title)
        self.layout.addWidget(self.update_post_code_edit)
        self.layout.addWidget(self.new_post_title_edit)
        self.layout.addWidget(self.new_post_text_edit)
        self.layout.addWidget(submit_btn)

        self.add_back_button(self.blog_menu)

    def update_post_submit(self):
        """Update an existing post."""
        code_text = self.update_post_code_edit.text().strip()
        title = self.new_post_title_edit.text().strip()
        text = self.new_post_text_edit.toPlainText().strip()

        # All fields are required
        if not code_text or not title or not text:
            self.show_warning("Input Error", "All fields are required.")
            return
        
        # Convert code to integer
        try:
            code = int(code_text)
        except ValueError:
            self.show_warning("Input Error", "Post code must be an integer.")
            return
        
        # Try to update the post
        try:
            self.controller.update_post(code, title, text)
            self.show_info("Success", "Post updated.")
            self.blog_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()

    def delete_post_screen(self):
        """Screen to delete an existing post."""
        self.clear_layout()

        title = QLabel("Delete Post")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.delete_post_code_edit = QLineEdit()
        self.delete_post_code_edit.setPlaceholderText("Post code (integer)")

        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(self.delete_post_submit)

        # Add widgets to layout
        self.layout.addWidget(title)
        self.layout.addWidget(self.delete_post_code_edit)
        self.layout.addWidget(delete_btn)

        self.add_back_button(self.blog_menu)

    def delete_post_submit(self):
        """Delete an existing post."""
        code_text = self.delete_post_code_edit.text().strip()
        # Validate input
        if not code_text:
            self.show_warning("Input Error", "Post code is required.")
            return
        
        # Convert code to integer
        try:
            code = int(code_text)
        except ValueError:
            self.show_warning("Input Error", "Post code must be an integer.")
            return
        
        # Search for the post first
        try:
            post = self.controller.search_post(code)
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()
            return
        
        # Not found
        if not post:
            self.show_info("Not Found", "There is no post with this code.")
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete post '{post.title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Try to delete the post
        try:
            self.controller.delete_post(code)
            self.show_info("Success", "Post deleted.")
            self.blog_menu()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before handling posts.")
            self.main_menu()
        except IllegalOperationException:
            self.show_error("Error", "Cannot delete this post.")

    def list_posts_screen(self):
        """List all posts in the current blog."""
        self.clear_layout()

        title = QLabel("List All Posts from Current Blog")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.posts_text = QPlainTextEdit()
        self.posts_text.setReadOnly(True)

        self.layout.addWidget(title)
        self.layout.addWidget(self.posts_text)

        # Try to list posts
        try:
            posts = self.controller.list_posts()
        except IllegalAccessException:
            self.show_error("Error", "You must log in first.")
            self.authentication_menu()
            return
        except NoCurrentBlogException:
            self.show_error("Error", "Set a current blog before listing posts.")
            self.main_menu()
            return
        
        # Display the posts if any
        if posts:
            lines = []
            for post in posts:
                lines.append(f"Code: {post.code}")
                lines.append(f"Title: {post.title}")
                lines.append(post.text)
                lines.append("-" * 40)
            self.posts_text.setPlainText("\n".join(lines))
        else:
            self.posts_text.setPlainText("No posts in this blog.")

        self.add_back_button(self.blog_menu)


def main():
    app = QApplication(sys.argv)
    window = BloggingGUI()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
