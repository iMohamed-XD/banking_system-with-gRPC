# Proto Files: Line by Line

This guide explains the four Protocol Buffers (`.proto`) contracts in this project. A `.proto` file describes the data exchanged over gRPC and the remote methods that accept that data. The Python files ending in `_pb2.py` and `_pb2_grpc.py` are generated from these contracts.

## Shared ideas

- `syntax = "proto3";` selects Protocol Buffers version 3 syntax.
- `package banking;` puts service and message names under the `banking` namespace. RPC paths therefore have names such as `/banking.BankGateway/Login`.
- `service` groups the remote procedures offered by a server.
- `rpc Method (Request) returns (Reply);` declares one unary call: one request message in, one reply message out.
- `message` defines a structured data type.
- Each message field has a type, a name, and a field number. For example, `string username = 1;`. The field number is used in the encoded wire data. Keep existing field numbers stable when evolving a contract; assign new numbers to new fields.
- `string` is text, `bool` is true/false, and `int64` is a signed 64-bit integer. Money fields use integer cents, so `$12.50` is sent as `1250` without floating-point rounding.
- Semicolons end declarations. Braces group service methods and message fields.

## `proto/gateway.proto`

This is the public contract used by the interactive client. The client talks to `BankGateway`; the gateway then calls the backend services.

```proto
syntax = "proto3";
```
Selects proto3 syntax for this file.

```proto
package banking;
```
Places these names in the `banking` namespace.

```proto
service BankGateway {
```
Begins the public gateway service declaration.

```proto
  rpc Login (LoginRequest) returns (LoginReply);
```
Declares the login call. The client sends username and password in `LoginRequest`; the gateway replies with a `LoginReply` after asking AuthService to check them.

```proto
  rpc GetBalance (BalanceRequest) returns (BalanceReply);
```
Declares the balance call. The request names an account; the reply carries the lookup result and balance.

```proto
  rpc Transfer (TransferRequest) returns (TransferReply);
```
Declares the transfer call. The request contains both account IDs and the amount; the reply reports success or failure and, on success, the resulting balances.

```proto
}
```
Ends `BankGateway`.

```proto
message LoginRequest { string username = 1; string password = 2; }
```
Defines the gateway login request. Field 1 is the username; field 2 is the password.

```proto
message LoginReply { bool success = 1; string message = 2; string account_id = 3; }
```
Defines the gateway login reply. Field 1 says whether login passed; field 2 gives readable status; field 3 is the account ID associated with the authenticated demo user.

```proto
message BalanceRequest { string account_id = 1; }
```
Defines a balance lookup request. Its only field is the account to look up.

```proto
message BalanceReply {
```
Begins the balance response type.

```proto
  bool success = 1;
```
Field 1 indicates whether the lookup succeeded.

```proto
  string message = 2;
```
Field 2 contains a readable result such as `Balance retrieved` or `Account not found`.

```proto
  string account_id = 3;
```
Field 3 identifies the account returned by the service.

```proto
  int64 balance_cents = 4;
```
Field 4 contains the balance as integer cents.

```proto
}
```
Ends `BalanceReply`.

```proto
message TransferRequest {
```
Begins the transfer request type.

```proto
  string from_account = 1;
```
Field 1 is the account that sends money.

```proto
  string to_account = 2;
```
Field 2 is the account receiving money.

```proto
  int64 amount_cents = 3;
```
Field 3 is the amount to transfer in cents. The account service checks that it is positive and that the source has enough funds.

```proto
}
```
Ends `TransferRequest`.

```proto
message TransferReply {
```
Begins the transfer response type.

```proto
  bool success = 1;
```
Field 1 indicates whether the account service applied the transfer.

```proto
  string message = 2;
```
Field 2 explains the result.

```proto
  int64 from_balance_cents = 3;
```
Field 3 returns the sender's balance after the operation (or the current balance on a validation failure when available).

```proto
  int64 to_balance_cents = 4;
```
Field 4 returns the recipient's balance after the operation (or the current balance on a validation failure when available).

```proto
}
```
Ends `TransferReply`.

## `proto/auth.proto`

This is the private contract between the gateway and AuthService. Its login message names start with `Auth` so they do not collide with the gateway's `LoginRequest` and `LoginReply` in the shared `banking` package.

```proto
syntax = "proto3";
```
Selects proto3 syntax.

```proto
package banking;
```
Places the service and messages in the same namespace as the other project contracts.

```proto
service AuthService { rpc Login (AuthLoginRequest) returns (AuthLoginReply); }
```
Declares AuthService and its `Login` RPC. The gateway sends an `AuthLoginRequest`; AuthService returns an `AuthLoginReply`.

```proto
message AuthLoginRequest { string username = 1; string password = 2; }
```
Defines the backend authentication request. Field 1 is the username and field 2 is the password.

```proto
message AuthLoginReply { bool success = 1; string message = 2; string user_id = 3; }
```
Defines the authentication result. Field 1 indicates whether the credentials matched; field 2 gives a result message; field 3 contains the user's account ID when successful.

## `proto/account.proto`

This contract defines balance lookup and balance adjustment methods on AccountService.

```proto
syntax = "proto3";
```
Selects proto3 syntax.

```proto
package banking;
```
Uses the shared `banking` namespace.

```proto
service AccountService {
```
Begins the account service declaration.

```proto
  rpc GetBalance (AccountRequest) returns (AccountReply);
```
Declares a balance lookup using an `AccountRequest` and returning an `AccountReply`.

```proto
  rpc AdjustBalance (AdjustBalanceRequest) returns (AccountReply);
```
Declares the transfer operation used by the gateway. It accepts both account IDs and an amount, then returns an `AccountReply` containing success, a message, and resulting balances.

```proto
}
```
Ends `AccountService`.

```proto
message AccountRequest { string account_id = 1; }
```
Defines the balance lookup input. Field 1 is the account ID.

```proto
message AdjustBalanceRequest { string from_account = 1; string to_account = 2; int64 amount_cents = 3; }
```
Defines the account service's transfer input. Field 1 is the sender, field 2 the receiver, and field 3 the positive amount in cents.

```proto
message AccountReply { bool success = 1; string message = 2; string account_id = 3; int64 balance_cents = 4; int64 from_balance_cents = 5; int64 to_balance_cents = 6; }
```
Defines the shared reply used by both account RPCs. Field 1 is the success flag; field 2 is a readable result; fields 3 and 4 carry the account ID and balance for lookups; fields 5 and 6 carry the sender and receiver balances for transfers. Fields not relevant to a particular call have their proto3 default values.

## `proto/transaction.proto`

This contract defines the gateway's request to save a successful transfer in TransactionService.

```proto
syntax = "proto3";
```
Selects proto3 syntax.

```proto
package banking;
```
Uses the shared `banking` namespace.

```proto
service TransactionService { rpc RecordTransfer (TransferRecordRequest) returns (TransferRecordReply); }
```
Declares TransactionService and its `RecordTransfer` RPC. It accepts the transfer details and returns a recording result.

```proto
message TransferRecordRequest { string from_account = 1; string to_account = 2; int64 amount_cents = 3; }
```
Defines what the gateway sends to record a transfer. Field 1 is the source account; field 2 is the destination; field 3 is the transferred amount in cents.

```proto
message TransferRecordReply { bool success = 1; string message = 2; string transaction_id = 3; }
```
Defines the recording result. Field 1 says whether the history write succeeded; field 2 gives a readable status; field 3 is the generated transaction ID, such as `TX0001`.

## How the contracts work together

1. The client calls `BankGateway.Login` with `LoginRequest`.
2. The gateway maps that request to `AuthLoginRequest` and calls AuthService. The backend reply is mapped back to `LoginReply`.
3. The client calls `BankGateway.GetBalance`; the gateway maps it to AccountService's `GetBalance` request.
4. For a transfer, the client calls `BankGateway.Transfer`. The gateway calls `AccountService.AdjustBalance` to validate and update the JSON-backed balances. If that succeeds, the gateway calls `TransactionService.RecordTransfer` to write the history entry.
5. The generated protobuf classes serialize requests and replies for gRPC. After changing any `.proto` file, regenerate the Python files with the `grpc_tools.protoc` command in the project README.
