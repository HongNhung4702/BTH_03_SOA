import jwt, datetime, json
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import User, Product
from .serializers import ProductSerializer
from .utils import jwt_required  # ⬅️ import decorator


# -------------------- LOGIN --------------------
@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            userName = data.get("userName") or data.get("UserName")
            password = data.get("password") or data.get("Password")

            user = User.objects.filter(UserName=userName, Password=password).first()
            if not user:
                return JsonResponse({"error": "Sai username hoặc password"}, status=401)

            payload = {
                "IdUser": user.IdUser,
                "UserName": user.UserName,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=5)
            }
            token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

            user.Token = token
            user.save()

            return JsonResponse({"token": token})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


# -------------------- AUTH CHECK --------------------
@method_decorator(csrf_exempt, name='dispatch')
class AuthView(View):
    def get(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({"error": "Thiếu Authorization header"}, status=401)

        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            return JsonResponse({
                "message": "Token hợp lệ, bạn đã xác thực thành công!",
                "data": payload
            })
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token đã hết hạn"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Token không hợp lệ"}, status=401)


# -------------------- HELLO WORLD --------------------
@method_decorator(csrf_exempt, name='dispatch')
class HelloView(View):
    def get(self, request):
        return JsonResponse({"message": "Hello World!"})


# -------------------- PRODUCTS API --------------------
@method_decorator(csrf_exempt, name='dispatch')
class ProductListCreateView(APIView):
    """
    GET /products -> list all products
    POST /products -> create new product
    """
    @jwt_required
    def get(self, request):
        products = Product.objects.all().order_by('id')
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    @jwt_required
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class ProductDetailView(APIView):
    """
    GET /products/<id> -> retrieve
    PUT /products/<id> -> update
    DELETE /products/<id> -> delete
    """
    @jwt_required
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    @jwt_required
    def put(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @jwt_required
    def delete(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
