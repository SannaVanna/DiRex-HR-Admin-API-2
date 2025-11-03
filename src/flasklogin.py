from flask_login import LoginManager

# create a LoginManager instance
login_manager = LoginManager()


# Provide a user_loader callback for flask-login. This avoids the
# "Missing user_loader or request_loader" exception by returning the
# user object (Admin) for a given user_id. Import the model inside
# the function to prevent circular imports at module import time.
@login_manager.user_loader
def load_user(user_id):
	try:
		# Import here to avoid circular import issues
		from .models import Admin
		# SQLAlchemy expects integer primary keys
		return Admin.query.get(int(user_id))
	except Exception:
		return None