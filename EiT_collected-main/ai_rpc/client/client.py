import grpc
from concurrent import futures
import threading
import image_processing_pb2
import image_processing_pb2_grpc
from PIL import Image
import numpy as np
import io
import time
import os


def get_all_files(directory):
    return [directory + f for f in os.listdir(directory)]

def load_images(image_paths):
    images = []
    for image_path in image_paths:
        image = Image.open(image_path)
        images.append(image)
    return images

def image_to_byte_arrays(images):
    imgByteArrs = []
    for image in images:
        imgByteArr = io.BytesIO()
        image.save(imgByteArr, format='PNG')
        imgByteArr = imgByteArr.getvalue()
        imgByteArrs.append(imgByteArr)
    return imgByteArrs

def detect_objects(image_byte_arrays, stub, image_paths):
    for i, image_byte_array in enumerate(image_byte_arrays):
        request = image_processing_pb2.ImageRequest()
        request.image_data = image_byte_array
        print(f'Sending request with image of size {len(image_byte_array)}', flush=True)
        response = stub.ProcessImage(request)
        if response.result == '[]':
            print(f'No object detected in {image_paths[i]}')
        print(response)

def run():
    channel = grpc.insecure_channel('localhost:50051')
    stub = image_processing_pb2_grpc.ImageProcessingStub(channel)
    directory = "../../datasets/coco/smallval2017/"
    image_paths = get_all_files(directory)
    images = load_images(image_paths)
    image_byte_arrays = image_to_byte_arrays(images)
    detect_objects(image_byte_arrays, stub, image_paths)

def main():
    backend_servers = ["localhost:50051"]
    #backend_servers = ["localhost:50051", "localhost:50052"]
    #backend_servers = ["192.168.10.184:50051", "192.168.10.155:50052"]
    #backend_servers = ["192.168.10.155:50052"]

    for backend_server in backend_servers:
        server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
        image_processing_pb2_grpc.add_ImageProcessingServicer_to_server(image_processing_pb2_grpc.ImageProcessingServicer(), server)
        server.add_insecure_port(backend_server)
        server.start()
        print(f"Server started at {backend_server}")
        print("Client started")
        start_time = time.time()
        run()
        stop_time = time.time()
        print(f"Time taken: {stop_time - start_time}")
        server.stop(0)
        print(f"Server stopped at {backend_server}")

    

if __name__ == "__main__":
    main()
