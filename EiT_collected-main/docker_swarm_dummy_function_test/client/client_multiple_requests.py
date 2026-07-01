import grpc
import hello_pb2
import hello_pb2_grpc
import time

def run():
    # Connect to the gRPC server at the specified address
    with grpc.insecure_channel('localhost:50051') as channel:
        stub = hello_pb2_grpc.HelloServiceStub(channel)

        # Simulate multiple requests
        for i in range(10):
            request = hello_pb2.HelloRequest(name=f'Client {i}')
            response = stub.SayHello(request)
            print(f"Received from server: {response.message}")
            time.sleep(1)

if __name__ == '__main__':
    run()
