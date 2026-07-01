import grpc
from concurrent import futures
import time
import io
from PIL import Image
import image_processing_pb2
import image_processing_pb2_grpc
import time
from ultralytics import YOLO
import numpy as np

import socket


class PersistentLogger:
    def __init__(self, log_file_path):
        self.log_file_path = log_file_path
        self.log_file = open(self.log_file_path, "a")  # Open the file in append mode
        self.worker_name = socket.gethostname()       # Get the worker hostname

    def log(self, message):
        timestamp = int(time.time())  # Get the current epoch time
        log_entry = f"{timestamp}\t{self.worker_name}\t{message}\n"
        self.log_file.write(log_entry)  # Write the log entry
        self.log_file.flush()           # Ensure the log is immediately written to disk

    def close(self):
        self.log_file.close()


model = YOLO("yolo11n.pt")
logger = PersistentLogger("/home/user/logfile.log")

def process_image(image_data, model):
    image = Image.open(io.BytesIO(image_data))
    results = model.predict(image, show=False, verbose=False)
    #best_index = results[0].top1
    # get bounding box of first prediction
    #numpy array with 6 -1 values
    result_array = np.array([-1.0, -1.0, -1.0, -1.0, -1.0, -1.0])
    if not (len(results[0].boxes.data.tolist()) == 0):
        result_array = results[0].boxes.data.tolist()[0]
    return result_array

    #prediction = result.pred[0]
    #boxes = prediction[:, :4].tolist()
    #return image_processing_pb2.ImageResponse.Result(f'categrorized as: {prediction}, boxes: {boxes}')


class ImageProcessingServicer(image_processing_pb2_grpc.ImageProcessingServicer):
    def ProcessImage(self, request, context):
        start_time = time.time()
        image_data = request.image_data
        result = process_image(image_data, model)
        stop_time = time.time()
        result = np.append(result, (stop_time - start_time) * 1000)
        #print(str(result))
        #print("\n")
        logger.log("Task running: " + str(result))
        return image_processing_pb2.ImageResponse(result=str(result))

def server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    image_processing_pb2_grpc.add_ImageProcessingServicer_to_server(ImageProcessingServicer(), server)
    server.add_insecure_port('[::]:50052')
    server.start()
    print("gRPC server started on port 50052...")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    server()
