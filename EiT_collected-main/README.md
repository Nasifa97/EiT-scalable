# Project overview

## Directories

- `ai`: Test of having ai running locally
- `datasets`: local datasets
- `ai_rpc`: Test of rcp call with ai service
- `docker_swarm_dummy_function_test`: testing deployment with docker swarm

## Setup

### init local git

First setup git usernames and email, to be able to init git

```bash
git config --global user.name "Your Name"
git config --global user.email "youremail@example.com"
```

init using vscode



# Building the project and deplaying to docker swarm

## Check workers connected to the manager

```bash
docker node ls
```

## Leaving a docker swarm from the worker node

```bash
docker swarm leave --force
```

## Creating manager 

```bash
docker swarm init #--advertise-addr 192.168.10.157
```

will reply with

```
To add a worker to this swarm, run the following command:

    docker swarm join --token SWMTKN-1-3j8ja04svscz6rdlxg2yg4kov4wemv3ayse936glq1yheuhbkt-8z31wrydfacp1crlxm95eg2a9 192.168.10.157:2377

To add a manager to this swarm, run 'docker swarm join-token manager' and follow the instructions.
``` 

edit add_workers.sh by putting correct token and manager ip and run the script 

```bash
cd scripts
chmod +x add_workers.sh
./add_workers.sh 
```


### Creating proto files

```bash
python3 -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. hello.proto
```


### building the docker file
In the terminal, navigate to the folder containing the Dockerfile and run:

```bash
docker build -t grpc-server:latest .
```
Run the container to test if it works as expected:

```bash
docker run -p 50051:50051 grpc-server:latest
```


### docker-compose.yml file
Build the Image for ARM Architecture: On your manager PC (x86_64), use Docker Buildx to build a multi-architecture image:

```bash
docker buildx create --use
docker buildx build --platform linux/arm64 -t jonasskovbakke/CHANGETHISPLEASE:latest . --push
```

### Deploy the stack
In the docker-compose.yml the number of services are defined to deploy:


```bash
docker stack deploy -c docker-compose.yml grpc-stack
```

### Scaling the service

```bash
docker service scale grpc-stack_grpc-server=5
```

View the service running

```bash
docker service ls
docker service ps grpc-stack_grpc-server
```

remember to shut the services down when done

```bash
docker stack rm grpc-stack
```



## Setup of ssh-key on raspberry pies

Push public ssh key from manager on to Pis, to have passwordless ssh connection.

```bash
ssh-keygen -t rsa -b 4096
cat ~/.ssh/id_rsa.pub | ssh user@192.168.10.163 'mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys'
cat ~/.ssh/id_rsa.pub | ssh user@192.168.10.184 'mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys'
cat ~/.ssh/id_rsa.pub | ssh user@192.168.10.155 'mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys'
cat ~/.ssh/id_rsa.pub | ssh user@192.168.10.167 'mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys'
```

## Dependency number

```bash
sudo apt-get install bc
```
