import grpc
from concurrent import futures
import time
import cv2 as cv
import numpy as np
from matplotlib import pyplot as plt
import io
from PIL import Image
import image_processing_pb2
import image_processing_pb2_grpc
import os
import time
from ultralytics import YOLO

model = YOLO("yolo11n.pt")

def process_image(image_data, model):
    image = Image.open(io.BytesIO(image_data))
    results = model.predict(image, show=False, verbose=False)
    #best_index = results[0].top1
    # get bounding box of first prediction
    if len(results[0].boxes.data.tolist()) == 0:
        image_processing_pb2.ImageResponse.result = f'[]'
    else:
        image_processing_pb2.ImageResponse.result = f'{results[0].boxes.data.tolist()[0]}'

    return image_processing_pb2.ImageResponse.result
    #prediction = result.pred[0]
    #boxes = prediction[:, :4].tolist()
    #return image_processing_pb2.ImageResponse.Result(f'categrorized as: {prediction}, boxes: {boxes}')


class ImageProcessingServicer(image_processing_pb2_grpc.ImageProcessingServicer):
    def ProcessImage(self, request, context):
        image_data = request.image_data
        result = process_image(image_data, model)
        return image_processing_pb2.ImageResponse(result=result)

def server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    image_processing_pb2_grpc.add_ImageProcessingServicer_to_server(ImageProcessingServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server started on port 50051...")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    server()
