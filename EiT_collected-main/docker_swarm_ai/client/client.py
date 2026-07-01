import grpc
import image_processing_pb2
import image_processing_pb2_grpc
from PIL import Image
import io
import os
import time
import numpy as np
import sys  # Import sys to handle command-line arguments

def get_all_files(directory):
    return [os.path.join(directory, f) for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]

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
    array_of_results = []
    for i, image_byte_array in enumerate(image_byte_arrays):
        request = image_processing_pb2.ImageRequest()
        request.image_data = image_byte_array
        start_time = time.time()
        response = stub.ProcessImage(request)
        stop_time = time.time()
        numpy_array = np.fromstring(response.result.strip("[]"), sep=" ")
        millis = (stop_time - start_time) * 1000
        numpy_array = np.append(numpy_array, millis)
        array_of_results.append(numpy_array)
    return array_of_results

def run(output_folder_name=None):
    # Connect to the gRPC server
    server_address = "192.168.20.165:50052"  # Change to the actual server address if not local
    channel = grpc.insecure_channel(server_address)
    stub = image_processing_pb2_grpc.ImageProcessingStub(channel)

    # Load images
    directory = "../../datasets/coco/medval2017/"
    image_paths = get_all_files(directory)
    images = load_images(image_paths)
    image_byte_arrays = image_to_byte_arrays(images)

    # Perform detection
    start_time = time.time()
    result = detect_objects(image_byte_arrays, stub, image_paths)
    stop_time = time.time()

    # Create results folder
    if not os.path.exists('results'):
        os.makedirs('results')

    # Use provided output folder name or generate one using current time
    if output_folder_name is None:
        output_folder_name = time.strftime("%Y-%m-%d-%H:%M:%S")
    results_folder = f'results/{output_folder_name}'
    if not os.path.exists(results_folder):
        os.makedirs(results_folder)

    # Write results to file
    with open(f'{results_folder}/results{os.getpid()}.txt', 'w') as f:
        for i, res in enumerate(result):
            f.write("[" + " ".join(map(str, res)) + "]" + "\n")
    print(f"Results written to {results_folder}")

if __name__ == "__main__":
    print("Starting client...")

    # Check for an optional argument for the output folder name
    output_folder_name = sys.argv[1] if len(sys.argv) > 1 else None
    run(output_folder_name)
