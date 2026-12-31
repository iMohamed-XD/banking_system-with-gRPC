"""Small gRPC bank service used to demonstrate real unary RPCs."""
from concurrent import futures
from pathlib import Path
import sys
from threading import Lock

import grpc
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import gateway_pb2
import gateway_pb2_grpc
import auth_pb2
import auth_pb2_grpc
import account_pb2
import account_pb2_grpc
import transaction_pb2
import transaction_pb2_grpc


class BankGateway(gateway_pb2_grpc.BankGatewayServicer):
    def __init__(self):
        self.auth = auth_pb2_grpc.AuthServiceStub(grpc.insecure_channel("127.0.0.1:50052"))
        self.accounts = account_pb2_grpc.AccountServiceStub(grpc.insecure_channel("127.0.0.1:50053"))
        self.transactions = transaction_pb2_grpc.TransactionServiceStub(grpc.insecure_channel("127.0.0.1:50054"))

    def Login(self, request, context):
        result = self.auth.Login(auth_pb2.AuthLoginRequest(username=request.username, password=request.password))
        return gateway_pb2.LoginReply(success=result.success, message=result.message, account_id=result.user_id)

    def GetBalance(self, request, context):
        print(f"[server] received GetBalance(account_id={request.account_id})", flush=True)
        result = self.accounts.GetBalance(account_pb2.AccountRequest(account_id=request.account_id))
        reply = gateway_pb2.BalanceReply(success=result.success, message=result.message,
                                         account_id=result.account_id, balance_cents=result.balance_cents)
        print(f"[server] sending {reply}", flush=True)
        return reply

    def Transfer(self, request, context):
        print(f"[server] received Transfer(from={request.from_account}, to={request.to_account}, "
              f"cents={request.amount_cents})", flush=True)
        result = self.accounts.AdjustBalance(account_pb2.AdjustBalanceRequest(
            from_account=request.from_account, to_account=request.to_account,
            amount_cents=request.amount_cents))
        if result.success:
            self.transactions.RecordTransfer(transaction_pb2.TransferRecordRequest(
                from_account=request.from_account, to_account=request.to_account,
                amount_cents=request.amount_cents))
        reply = gateway_pb2.TransferReply(success=result.success, message=result.message,
                from_balance_cents=result.from_balance_cents, to_balance_cents=result.to_balance_cents)
        print(f"[server] sending {reply}", flush=True)
        return reply


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    gateway_pb2_grpc.add_BankGatewayServicer_to_server(BankGateway(), server)
    server.add_insecure_port("127.0.0.1:50051")
    server.start()
    print("[server] gRPC BankGateway listening on 127.0.0.1:50051", flush=True)
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
