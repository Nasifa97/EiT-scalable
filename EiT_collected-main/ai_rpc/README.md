# AI rpc test

## Install 

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
```

## .proto file

Build the .proto file into each both client and server directory

```bash
python3 -m grpc_tools.protoc -I=. --python_out=client/. --grpc_python_out=client/. image_processing.proto
python3 -m grpc_tools.protoc -I=. --python_out=server/. --grpc_python_out=server/. image_processing.proto
```

## Server

```bash
python3 server.py
```

## Client

```bash
python3 client.py
```

## legacy
```bash
sudo apt update
sudo apt install -y protobuf-compiler
```




