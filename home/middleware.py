import jwt
from django.conf import settings
from django.http import JsonResponse

class JWTAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        # ✅ Chỉ yêu cầu xác thực cho /hello và /products/
        if path.startswith("/hello") or path.startswith("/products"):
            auth_header = request.headers.get("Authorization")

            if not auth_header:
                return JsonResponse({"error": "Thiếu Authorization header"}, status=401)

            # Lấy token từ header (dạng: Bearer <token>)
            parts = auth_header.split(" ")
            if len(parts) != 2 or parts[0].lower() != "bearer":
                return JsonResponse({"error": "Authorization header không hợp lệ"}, status=401)

            token = parts[1]

            try:
                # Giải mã token để kiểm tra hợp lệ
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

                # Lưu payload vào request (nếu cần dùng trong view)
                request.user_data = payload

            except jwt.ExpiredSignatureError:
                return JsonResponse({"error": "Token đã hết hạn"}, status=401)
            except jwt.InvalidTokenError:
                return JsonResponse({"error": "Token không hợp lệ"}, status=401)

        # Tiếp tục xử lý request nếu token hợp lệ hoặc không yêu cầu xác thực
        response = self.get_response(request)
        return response
