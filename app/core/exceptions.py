class AppException(Exception):

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

class AuthenticationError(AppException):
    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message, status_code=401)

class InvalidTokenError(AppException):
    def __init__(self, message: str = "Invalid or expired token"):
        super().__init__(message, status_code=401)

class JobNotFoundError(AppException):
    def __init__(self, job_id: str):
        super().__init__(f"Job '{job_id}' not found", status_code=404)

class QueueFullError(AppException):
    def __init__(self, message: str = "Processing queue is full, try again later"):
        super().__init__(message, status_code=503)
