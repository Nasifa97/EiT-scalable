import grpc
import hello_pb2
import hello_pb2_grpc

def run():
    # Connect to the gRPC server at the specified address
    with grpc.insecure_channel('localhost:50051') as channel:
        # Create a stub to interact with the server
        stub = hello_pb2_grpc.HelloServiceStub(channel)
        
        # Create a request message
        request = hello_pb2.HelloRequest(name='Client User')
        
        # Call the SayHello method and receive a response
        response = stub.SayHello(request)
        
        # Print the response from the server
        print(f"Received from server: {response.message}")

if __name__ == '__main__':
    run()