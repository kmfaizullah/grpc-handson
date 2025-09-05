# Building a Production-Ready gRPC Architecture with Django Client

**Author:** K. M. Faizullah Fuhad  
**Date:** 2025-09-05

---

## Introduction

gRPC is a modern, high-performance RPC (Remote Procedure Call) framework developed by Google. It enables services written in different languages to communicate efficiently over HTTP/2, using **Protocol Buffers (Protobuf)** as the interface definition language.

This guide walks through creating a gRPC server for authentication, a Django-based gRPC client, and important production considerations. It also serves as a reference for future implementation.

---

## Project Overview

Our architecture involves:

- **gRPC Server (`server.py`)**: Handles authentication APIs — `Register`, `Login`, `GetProfile`.  
- **Django Client (`ConsumerApp`)**: Calls gRPC server APIs via generated Protobuf stubs.  
- **Protobuf (`auth.proto`)**: Defines services, requests, and responses.

Server and client can run on **different ports or machines**.

---

## 1. Defining the gRPC Contract

`auth.proto`:

```proto
syntax = "proto3";

package proto_data;

option python_package = "authclient.proto_data";

service AuthService {
  rpc Register(RegisterRequest) returns (RegisterResponse);
  rpc Login(LoginRequest) returns (LoginResponse);
  rpc GetProfile(ProfileRequest) returns (ProfileResponse);
}

message RegisterRequest {
  string username = 1;
  string password = 2;
  string email = 3;
}

message RegisterResponse {
  bool success = 1;
  string message = 2;
}

message LoginRequest {
  string username = 1;
  string password = 2;
}

message LoginResponse {
  bool success = 1;
  string message = 2;
}

message ProfileRequest {
  string username = 1;
}

message ProfileResponse {
  bool success = 1;
  string username = 2;
  string email = 3;
  string message = 4;
}
```

Notes:
- `package proto_data` organizes the service namespace.
- `option python_package` ensures proper relative imports in Python.
- Field numbers maintain backward compatibility.

---

## 2. Generating Python gRPC Stubs

```bash
python -m grpc_tools.protoc \
  -I=. \
  --python_out=./authclient/proto_data \
  --grpc_python_out=./authclient/proto_data \
  ./auth.proto
```

- Generates `auth_pb2.py` (messages) and `auth_pb2_grpc.py` (stubs).
- Make `proto_data/` a package with `__init__.py`.
- Ensure relative imports:

```python
from . import auth_pb2 as auth__pb2
```

---

## 3. Implementing the gRPC Server

```python
import grpc
from concurrent import futures
import time
from authclient.proto_data import auth_pb2, auth_pb2_grpc

users = {}

class AuthService(auth_pb2_grpc.AuthServiceServicer):
    def Register(self, request, context):
        if request.username in users:
            return auth_pb2.RegisterResponse(success=False, message="Username exists")
        users[request.username] = {"password": request.password, "email": request.email}
        return auth_pb2.RegisterResponse(success=True, message="Registration successful")

    def Login(self, request, context):
        user = users.get(request.username)
        if user and user["password"] == request.password:
            return auth_pb2.LoginResponse(success=True, message="Login successful")
        return auth_pb2.LoginResponse(success=False, message="Invalid credentials")

    def GetProfile(self, request, context):
        user = users.get(request.username)
        if user:
            return auth_pb2.ProfileResponse(success=True, username=request.username, email=user["email"], message="Profile retrieved")
        return auth_pb2.ProfileResponse(success=False, username="", email="", message="User not found")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(AuthService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("gRPC server started on port 50051")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    serve()
```

- Uses in-memory dict (replace with DB in production).  
- Server listens on port 50051.  

---

## 4. Implementing the Django Client

`authclient/grpc_client.py`:

```python
import grpc
from .proto_data import auth_pb2, auth_pb2_grpc

class AuthGrpcClient:
    def __init__(self, host="localhost", port=50051):
        self.channel = grpc.insecure_channel(f"{host}:{port}")
        self.stub = auth_pb2_grpc.AuthServiceStub(self.channel)

    def register(self, username, password, email):
        request = auth_pb2.RegisterRequest(username=username, password=password, email=email)
        return self.stub.Register(request)

    def login(self, username, password):
        request = auth_pb2.LoginRequest(username=username, password=password)
        return self.stub.Login(request)

    def get_profile(self, username):
        request = auth_pb2.ProfileRequest(username=username)
        return self.stub.GetProfile(request)
```

Django view example:

```python
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .grpc_client import AuthGrpcClient

@csrf_exempt
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        client = AuthGrpcClient()
        response = client.login(username, password)
        return JsonResponse({"success": response.success, "message": response.message})
    return JsonResponse({"error": "Invalid method"}, status=405)
```

---

## 5. How gRPC Works

1. Client calls `stub.Login(LoginRequest(...))`.  
2. Request serialized via Protobuf → binary.  
3. Sent over HTTP/2 to server.  
4. Server deserializes → executes RPC → serializes response.  
5. Client deserializes → usable Python object.

**Protobuf Benefits:** compact, strongly typed, backward/forward compatible.

---

## 6. Production Considerations

- Use TLS/mTLS.  
- Add interceptors for logging, tracing, metrics, auth.  
- Version `.proto` files carefully.  
- Share proto files, not stubs, with partners.  
- For Django APIs, handle CSRF or use `django-cors-headers`.  
- Use persistent DB instead of in-memory storage.

---

## 7. Running the System

```bash
# Start server
python server.py

# Start Django client
python manage.py runserver 8000

# Test login
curl -X POST -d "username=john&password=mypassword" http://127.0.0.1:8000/login/
```

---

## 8. Folder Structure

```
ConsumerApp/
├── manage.py
├── auth.proto
├── authclient/
│   ├── __init__.py
│   ├── grpc_client.py
│   ├── views.py
│   └── proto_data/
│       ├── __init__.py
│       ├── auth_pb2.py
│       └── auth_pb2_grpc.py
└── server.py
```

---

## Conclusion

- gRPC + Protobuf enables efficient, strongly typed RPC communication.  
- Django can act as a gRPC client seamlessly.  
- Proper proto management, TLS, interceptors, and versioning are key for production systems.  
- Architecture is language-agnostic; services in Python, Go, Java can consume APIs.

> This document serves as a personal reference and educational article for gRPC with Django.

