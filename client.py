import grpc
import auth_pb2
import auth_pb2_grpc

def run():
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = auth_pb2_grpc.AuthServiceStub(channel)

        # Register user
        print("\n--- Register ---")
        response = stub.Register(auth_pb2.RegisterRequest(
            username="john", password="mypassword", email="john@example.com"
        ))
        print(response.message)

        # Try to login
        print("\n--- Login ---")
        response = stub.Login(auth_pb2.LoginRequest(username="john", password="mypassword"))
        print(response.message)

        # Get profile
        print("\n--- Get Profile ---")
        response = stub.GetProfile(auth_pb2.ProfileRequest(username="john"))
        if response.success:
            print(f"Username: {response.username}, Email: {response.email}")
        else:
            print(response.message)

if __name__ == "__main__":
    run()
