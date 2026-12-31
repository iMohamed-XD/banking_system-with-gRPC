# Banking System gRPC Demo

This demo has a client, a gateway, and three small backend services. Each process runs locally on its own port.

## Start it

Install dependencies with `python -m pip install -e .`, then generate all protobuf modules:

```powershell
python -m grpc_tools.protoc -I proto --python_out=proto --grpc_python_out=proto proto/gateway.proto proto/auth.proto proto/account.proto proto/transaction.proto
```

Open five terminals in the project root and run one command in each:

```powershell
python auth_service/server.py
python account_service/server.py
python transaction_service/server.py
python gateway/server.py
python client/client.py
```

Demo users are `alice` / `wonderland` (account 1001) and `bob` / `builder` (account 1002). User data, balances, and transfer history are stored in the JSON files in each service folder, so balances and history survive restarts. A transfer of 1250 cents means $12.50.

## Request path

`client -> gateway:50051 -> AuthService:50052 / AccountService:50053 / TransactionService:50054`

The client logs in through the gateway. The gateway forwards credentials to AuthService. For balance requests it calls AccountService. For transfers it asks AccountService to validate and atomically change balances, then asks TransactionService to record the successful transfer.

## Code guide

- `proto/*.proto`: contracts. `service` lists callable RPCs; each `rpc` names one request and response type. `message` defines typed fields. Field numbers are the stable wire identifiers; `int64` cents avoids floating point money arithmetic.
- `proto/*_pb2.py`: generated request and response message classes.
- `proto/*_pb2_grpc.py`: generated client stubs and server registration interfaces. Regenerate these after editing a proto; do not hand-edit them.
- `auth_service/server.py`: loads `users.json` through `UserDatabase`. `Auth.Login` checks credentials and returns a success flag, message, and account ID. `serve` creates a thread-pool gRPC server, registers the implementation, binds port 50052, starts it, and waits. `users.json` contains the sample users and demo passwords.
- `account_service/server.py`: uses `AccountDatabase` to read and update `accounts.json`. `GetBalance` returns a balance or not-found result. `AdjustBalance` validates account existence, same-account transfers, positive amount, and sufficient funds; then it writes the debit and credit together. The database lock prevents concurrent requests in this process from interleaving those changes. Balances are integer cents.
- `transaction_service/server.py`: uses `TransactionDatabase` to append successful transfer records to `transactions.json`. `RecordTransfer` assigns an increasing demo ID and stores account IDs and cents. Its `serve` registers the service on port 50054.
- `gateway/server.py`: imports all four contracts. `BankGateway.__init__` creates backend stubs, which are client proxies to the three service ports. `Login` forwards credentials and maps the user ID to the public account ID. `GetBalance` forwards the account lookup and maps the reply. `Transfer` forwards the balance adjustment, records it only on success, and returns balances. `serve` registers the public gateway on port 50051.
- `client/client.py`: connects to the gateway, builds a stub, logs in, exits if login fails, requests a balance, transfers $12.50 to account 1002, and requests the balance again. `money` formats cents for display.

All proto files use `syntax = "proto3"`; `package banking` namespaces the RPC paths. A request and response message are serialized by the generated code and sent over gRPC/HTTP/2. This is a learning demo: it uses local insecure transport and plaintext sample passwords, so it is not production banking software.

## WireShark packets

`tcp.port >= 50051 && tcp.port <= 50054 && (tcp contains "BankGateway" || tcp contains "successful" || tcp contains "retrieved" || tcp contains "recorded")`