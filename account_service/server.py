from concurrent import futures
from pathlib import Path
import sys
import grpc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import account_pb2
import account_pb2_grpc
from database import AccountDatabase

class Account(account_pb2_grpc.AccountServiceServicer):
    def __init__(self):
        self.database = AccountDatabase()

    def GetBalance(self, request, context):
        balance = self.database.get_balance(request.account_id)
        return account_pb2.AccountReply(success=balance is not None,
            message="Balance retrieved" if balance is not None else "Account not found",
            account_id=request.account_id, balance_cents=balance or 0)

    def AdjustBalance(self, request, context):
        success, message, src, dst = self.database.transfer(
            request.from_account, request.to_account, request.amount_cents)
        return account_pb2.AccountReply(success=success, message=message,
            from_balance_cents=src, to_balance_cents=dst)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    account_pb2_grpc.add_AccountServiceServicer_to_server(Account(), server)
    server.add_insecure_port("127.0.0.1:50053")
    server.start()
    print("AccountService listening on 127.0.0.1:50053", flush=True)
    server.wait_for_termination()

if __name__ == "__main__": serve()
