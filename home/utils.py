import jwt
from django.conf import settings
from django.http import JsonResponse
from functools import wraps

def jwt_required(view_func):
    """
    Decorator kiểm tra JWT token trong Authorization header.
    """
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return JsonResponse({"error": "Thiếu Authorization header"}, status=401)

        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            request.user_payload = payload  # có thể dùng ở view nếu cần
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token đã hết hạn"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Token không hợp lệ"}, status=401)

        return view_func(self, request, *args, **kwargs)
    return wrapper
