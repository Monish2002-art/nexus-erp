class ERPError(Exception):
    pass


class AuthenticationError(ERPError):
    pass


class ValidationError(ERPError):
    pass


class InsufficientStockError(ERPError):
    pass


class PermissionError(ERPError):
    pass
