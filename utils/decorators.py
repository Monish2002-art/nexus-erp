from utils.exceptions import PermissionError
from functools import wraps


def require_role(*roles):
    def decorator(function):
        @wraps(function)
        def wrapper(self, *args, **kwargs):
            if not getattr(self, "current_user", None):
                raise PermissionError("Login is required.")
            if "Admin" not in roles and self.current_user["role"] not in roles:
                raise PermissionError("You do not have permission for this operation.")
            return function(self, *args, **kwargs)
        return wrapper
    return decorator


def audit(action):
    def decorator(function):
        @wraps(function)
        def wrapper(self, *args, **kwargs):
            try:
                result = function(self, *args, **kwargs)
                self.log_action(action, "success")
                return result
            except Exception as error:
                self.log_action(action, f"failed: {error}")
                raise
        return wrapper
    return decorator
