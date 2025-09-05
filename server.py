import grpc
from concurrent import futures
import time

import auth_pb2
import auth_pb2_grpc

# In-memory "database"
users = {}

class AuthService(auth_pb2_grpc.AuthServiceServicer):
    def Register(self, request, context):
        print("===== comming users ===", users, request.username, request.password, request.email)
        if request.username in users:
            return auth_pb2.RegisterResponse(success=False, message="Username already exists")
        print("===== user registration =====")
        users[request.username] = {"password": request.password, "email": request.email}
        return auth_pb2.RegisterResponse(success=True, message="Registration successful")

    def Login(self, request, context):
        user = users.get(request.username)
        print("===== user ===", user)
        if user and user["password"] == request.password:
            return auth_pb2.LoginResponse(success=True, message="Login successful")
        return auth_pb2.LoginResponse(success=False, message="Invalid credentials")

    def GetProfile(self, request, context):
        user = users.get(request.username)
        print("===== getting user info ===== ", user)
        if user:
            return auth_pb2.ProfileResponse(
                success=True,
                username=request.username,
                email=user["email"],
                message="Profile retrieved"
            )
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
