from concurrent import futures
from pathlib import Path
import sys
import grpc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import auth_pb2
import auth_pb2_grpc
from database import UserDatabase

class Auth(auth_pb2_grpc.AuthServiceServicer):
    def __init__(self):
        self.database = UserDatabase()

    def Login(self, request, context):
        user = self.database.get_user(request.username)
        ok = user is not None and user["password"] == request.password
        return auth_pb2.AuthLoginReply(success=ok, message="Login successful" if ok else "Invalid credentials",
                                       user_id=user["account_id"] if ok else "")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(Auth(), server)
    server.add_insecure_port("127.0.0.1:50052")
    server.start()
    print("AuthService listening on 127.0.0.1:50052", flush=True)
    server.wait_for_termination()

if __name__ == "__main__": serve()
