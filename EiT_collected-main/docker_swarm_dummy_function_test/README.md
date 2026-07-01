
```bash
docker buildx create --use
docker buildx build --platform linux/arm64 -t jonasskovbakke/grpc-server:latest . --push
```

LOOK AT README in server directory to run the services!