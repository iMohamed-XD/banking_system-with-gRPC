from concurrent import futures
from pathlib import Path
import sys
import grpc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import transaction_pb2
import transaction_pb2_grpc
from database import TransactionDatabase

class Transactions(transaction_pb2_grpc.TransactionServiceServicer):
    def __init__(self):
        self.database = TransactionDatabase()

    def RecordTransfer(self, request, context):
        transaction_id = self.database.add_transfer(request.from_account, request.to_account,
                                                    request.amount_cents)
        return transaction_pb2.TransferRecordReply(success=True, message="Transfer recorded",
                                                    transaction_id=transaction_id)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    transaction_pb2_grpc.add_TransactionServiceServicer_to_server(Transactions(), server)
    server.add_insecure_port("127.0.0.1:50054")
    server.start()
    print("TransactionService listening on 127.0.0.1:50054", flush=True)
    server.wait_for_termination()

if __name__ == "__main__": serve()
