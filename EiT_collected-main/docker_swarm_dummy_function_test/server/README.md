# Docker swarm function test

This document tests the implementation of gRPC with docker swarm

## Setup

### Requirements

The only requirements for this test is the grpc libraries that are included in the `requirements.txt`

```txt
grpcio
grpcio-tools
```

**Note**: There is also a dependency on docker, but that is outside of the docker image

### Proto message definition

- The service running on the servers with the service `HelloService`.
- It will take a message `HelloRequest`, the contains the **string** `mame`.
- The return message is `HelloReply` containing the **string** `message` with a greeting to that name.

### Running the client

The client can just be run in the virtual environment of the project

```bash
python3 client.py
```

There is also a test of running multiple clients at once, that send one request a second for 10 seconds.

```bash
python3 client_multiple_requests.py & python3 client_multiple_requests.py & python3 client_multiple_requests.py 
```