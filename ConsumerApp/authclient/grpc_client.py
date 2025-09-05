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
