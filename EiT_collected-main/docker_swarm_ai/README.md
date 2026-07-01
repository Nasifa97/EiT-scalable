# Readme for test


```bash
docker buildx create --use
docker buildx build \
  --platform linux/amd64,linux/arm64  \
  -t jonasskovbakke/grpc-ai-server-base:latest \
  --cache-from=type=registry,ref=jonasskovbakke/my-docker-cache-base:latest \
  --cache-to=type=registry,ref=jonasskovbakke/my-docker-cache-base:latest,mode=max \
  . --push
```


```bash
docker buildx create --use
docker buildx build \
  --platform linux/amd64,linux/arm64  \
  -t jonasskovbakke/grpc-ai-server:latest \
  --cache-from=type=registry,ref=jonasskovbakke/my-docker-cache:latest \
  --cache-to=type=registry,ref=jonasskovbakke/my-docker-cache:latest,mode=max \
  . --push
```

```bash
docker stack deploy -c docker-compose.yml grpc-ai-server
```

```bash
docker service ls
docker service ps grpc-ai-server_grpc-server
```

```bash
docker stack rm grpc-ai-server 
```

```bash
ssh user@MetalCase1 "docker stats --no-stream"
ssh user@MetalCase2 "docker stats --no-stream"
ssh user@GreyCase "docker stats --no-stream"
```

Run the client multiple times at once

```bash
bash ../../scripts/run_multiple_python_scripts.sh client.py 20
```

```bash
docker service scale grpc-ai-server_grpc-server=6
```
