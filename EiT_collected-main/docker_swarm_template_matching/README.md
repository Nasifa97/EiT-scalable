# Step by step

## build proto files

Build the .proto file into both client and server directory

do it from the `proto` directory

Remember to be in an environment that has the proto library

```bash
python3 -m grpc_tools.protoc -I=. --python_out=../client/. --grpc_python_out=../client/. image_processing.proto
python3 -m grpc_tools.protoc -I=. --python_out=../server/. --grpc_python_out=../server/. image_processing.proto
```


```bash
docker buildx create --use
docker buildx build \
  --platform linux/amd64,linux/arm64  \
  -t jonasskovbakke/grpc-template-server:latest \
  --cache-from=type=registry,ref=jonasskovbakke/my-docker-template-cache:latest \
  --cache-to=type=registry,ref=jonasskovbakke/my-docker-template-cache:latest,mode=max \
  . --push
```
