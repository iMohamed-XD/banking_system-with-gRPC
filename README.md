# Banking System with gRPC

A simple terminal-based banking simulation built with Python and gRPC. The project demonstrates how a client communicates with a Gateway, and how the Gateway routes requests to three independent microservices.

The focus is on learning **gRPC, Protocol Buffers, and service-to-service communication**—not building a production banking system.

## Architecture

```text
                  Terminal Client
                        |
                       gRPC
                        |
                     Gateway
                  /     |      \
               gRPC   gRPC    gRPC
                /       |        \
          Auth Service Account  Transaction
                         Service  Service
             |             |        |
         users.json   accounts.json transactions.json
```

- The terminal client sends requests to the Gateway.
- The Gateway forwards each request to the appropriate service.
- Services communicate through gRPC when one needs another service.
- Each service owns its own JSON file and does not directly access another service's database.

## Services

### Gateway

**File:** `gateway/server.py`

The Gateway exposes the system's client-facing gRPC interface. It receives requests from the terminal client and forwards them to the relevant microservice. It contains routing logic, not the core banking logic.

### Auth Service

**Files:**
- `auth_service/server.py` — Implements user registration and login operations.
- `auth_service/database.py` — Loads and saves user records.
- `auth_service/users.json` — Stores registered users.

### Account Service

**Files:**
- `account_service/server.py` — Implements account-related operations, such as creating accounts and checking balances.
- `account_service/database.py` — Loads and saves account records.
- `account_service/accounts.json` — Stores account information and balances.

### Transaction Service

**Files:**
- `transaction_service/server.py` — Implements transfers and transaction-history operations. It can call the Account Service over gRPC when needed.
- `transaction_service/database.py` — Loads and saves transaction records.
- `transaction_service/transactions.json` — Stores transaction details.

### Terminal Client

**File:** `client/client.py`

Provides a text-based menu for users to interact with the system. It sends gRPC requests to the Gateway and displays the responses.

## Protocol Buffer Definitions

The `proto/` directory contains the `.proto` files that define the gRPC communication contracts:

- `auth.proto` — Authentication service methods and request/response messages.
- `account.proto` — Account service methods and request/response messages.
- `transaction.proto` — Transfer and transaction-history methods and messages.
- `gateway.proto` — The methods exposed by the Gateway to the terminal client.

A `.proto` file defines the RPC methods and the structure of messages exchanged between services. The Protobuf compiler generates Python message classes and gRPC client/server interfaces from these definitions.

## Technologies

- Python
- gRPC (`grpcio`)
- Protocol Buffers (`grpcio-tools`)
- JSON files for simple data persistence
- `uv` for dependency and environment management

## Setup

Clone the repository and enter its directory:

```bash
git clone https://github.com/iMohamed-XD/banking_system-with-gRPC.git
cd banking_system-with-gRPC
```

Install dependencies:

```bash
uv sync
```

## Generate gRPC Python Code

Run this from the project root whenever a `.proto` file is created or changed:

```bash
uv run python -m grpc_tools.protoc -I proto --python_out=proto --grpc_python_out=proto proto/auth.proto proto/account.proto proto/transaction.proto proto/gateway.proto
```

This generates the Python Protobuf message classes and gRPC stubs/interfaces used by the services and client.

## Running

Start the three services and the Gateway in separate terminals, then run the client. The exact startup commands and ports depend on the implementation.

Example client command:

```bash
uv run python client/client.py
```

## Project Goal

This project is an educational demonstration of:

- gRPC Remote Procedure Calls (RPC)
- Protobuf message definitions and serialization
- Client–Gateway–Service communication
- Communication between independent microservices
- Simple JSON-based persistence

It is a small banking simulation for learning network protocols, not a real or production-ready banking system.
