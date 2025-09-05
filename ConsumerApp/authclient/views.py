import json

from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
from .grpc_client import AuthGrpcClient
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def register_view(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        username = data.get("username")
        password = data.get("password")
        email = data.get("email")

        print("===== comming request ===", username, password, email)

        client = AuthGrpcClient()
        response = client.register(username, password, email)

        return JsonResponse({
            "success": response.success,
            "message": response.message
        })
    return JsonResponse({"error": "Invalid method"}, status=405)

@csrf_exempt
def login_view(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        username = data.get("username")
        password = data.get("password")

        print("====", username, password)


        client = AuthGrpcClient()
        response = client.login(username, password)

        return JsonResponse({
            "success": response.success,
            "message": response.message
        })
    return JsonResponse({"error": "Invalid method"}, status=405)

@csrf_exempt
def profile_view(request, username):
    client = AuthGrpcClient()
    response = client.get_profile(username)

    if response.success:
        return JsonResponse({
            "username": response.username,
            "email": response.email,
            "message": response.message
        })
    return JsonResponse({"error": response.message}, status=404)
