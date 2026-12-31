"""Interactive terminal client for the local BankGateway server."""
from pathlib import Path
import sys

import grpc
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import gateway_pb2
import gateway_pb2_grpc


def money(cents):
    return f"${cents / 100:.2f}"


def main():
    with grpc.insecure_channel("127.0.0.1:50051") as channel:
        stub = gateway_pb2_grpc.BankGatewayStub(channel)
        print("[client] connected to 127.0.0.1:50051")
        try:
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            login = stub.Login(gateway_pb2.LoginRequest(username=username, password=password), timeout=5)
            print(login.message)
            if not login.success:
                return

            account_id = login.account_id
            while True:
                print("\n1) Check my balance\n2) Transfer money\n3) Check another account\n4) Exit")
                choice = input("Choose an option: ").strip()
                try:
                    if choice == "1":
                        reply = stub.GetBalance(gateway_pb2.BalanceRequest(account_id=account_id), timeout=5)
                        print(f"{reply.message}: {money(reply.balance_cents)}")
                    elif choice == "2":
                        destination = input("Destination account ID: ").strip()
                        amount_text = input("Amount in dollars (for example 12.50): ").strip()
                        amount_cents = round(float(amount_text) * 100)
                        reply = stub.Transfer(gateway_pb2.TransferRequest(
                            from_account=account_id, to_account=destination, amount_cents=amount_cents), timeout=5)
                        print(reply.message)
                        if reply.success:
                            print(f"Your balance: {money(reply.from_balance_cents)}")
                    elif choice == "3":
                        other_id = input("Account ID: ").strip()
                        reply = stub.GetBalance(gateway_pb2.BalanceRequest(account_id=other_id), timeout=5)
                        if reply.success:
                            print(f"Account {reply.account_id}: {money(reply.balance_cents)}")
                        else:
                            print(reply.message)
                    elif choice == "4":
                        print("Goodbye.")
                        break
                    else:
                        print("Choose 1, 2, 3, or 4.")
                except ValueError:
                    print("Enter a valid amount, such as 12.50.")
                except grpc.RpcError as error:
                    print(f"Request failed: {error.details()}")
        except grpc.RpcError as error:
            print(f"Could not reach the banking services: {error.details()}")


if __name__ == "__main__":
    main()
