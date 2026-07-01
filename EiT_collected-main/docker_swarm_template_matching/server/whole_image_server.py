import grpc
from concurrent import futures
import time
import numpy as np
import image_processing_pb2
import image_processing_pb2_grpc


def template_matching(image, template):
    match_score = np.sum((image-template)**2)
    return match_score

def process_image(image_data, template_data, image_size, template_size):
    image = np.frombuffer(image_data, dtype=np.uint8).reshape(image_size, image_size)
    template = np.frombuffer(template_data, dtype=np.uint8).reshape(template_size, template_size)
    result_array = np.empty((image_size-template_size, image_size-template_size))
    for i in range(image_size-template_size):
        for j in range(image_size-template_size):
               result_array[i, j] = template_matching(image[i:i+template_size, j:j+template_size], template)
    best_match = np.min(result_array)
    best_match_index = np.where(result_array == best_match)
    best_match_x_index = best_match_index[0][0]
    best_match_y_index = best_match_index[1][0]
    return f"Best match is at position: x:{best_match_x_index} y:{best_match_y_index} value:{best_match}"

def process_matching_image_template(image_data, template_data, image_size, template_size):
    image = np.frombuffer(image_data, dtype=np.uint8).reshape(image_size, image_size)
    template = np.frombuffer(template_data, dtype=np.uint8).reshape(template_size, template_size)
    result = template_matching(image, template)
    return result

def process_partial_image_template(image_data, template_data, image_size, template_size, start_index, end_index):
    modulo = (image_size-template_size)
    image = np.frombuffer(image_data, dtype=np.uint8).reshape(image_size, image_size)
    template = np.frombuffer(template_data, dtype=np.uint8).reshape(template_size, template_size)
    result_array = np.empty((end_index-start_index))
    print(f"start_index: {start_index}, end_index: {end_index}, difference: {end_index-start_index}")
    lowest_value = 90000
    best_x = -1
    best_y = -1
    for i in range(start_index, end_index):
        index_x = i // (modulo)
        index_y = i % (modulo)
        print(f"i: {i}, index_x: {index_x}, index_y: {index_y}")
        result_array[i-start_index] = template_matching(image[index_x:index_x+template_size, index_y:index_y+template_size], template)
        if lowest_value > result_array[i-start_index]:
            best_x = index_x
            best_y = index_y
            lowest_value = int(result_array[i-start_index])
    return best_x, best_y, lowest_value


class WholeImageTemplateProcessingServicer(image_processing_pb2_grpc.WholeImageTemplateProcessingServicer):
    def ProcessWholeImageTemplate(self, request, context):
        image_data = request.image_data
        image_size = request.image_size
        template_data = request.template_data
        template_size = request.template_size
        result = process_image(image_data, template_data, image_size, template_size)
        return image_processing_pb2.ImageResponse(result=result)
    
class SingleImageTemplateProcessingServicer(image_processing_pb2_grpc.SingleImageTemplateProcessingServicer):
    def ProcessSingleImageTemplate(self, request, context):
        image_data = request.image_data
        image_size = request.image_size
        template_data = request.template_data
        template_size = request.template_size
        result = process_matching_image_template(image_data, template_data, image_size, template_size)
        return image_processing_pb2.TemplateResponse(result=result)

class PartialImageTemplateProcessingServicer(image_processing_pb2_grpc.PartialImageTemplateProcessingServicer):
    def ProcessPartialImageTemplate(self, request, context):
        image_data = request.image_data
        image_size = request.image_size
        image_start_index = request.start_index
        image_end_index = request.end_index
        template_data = request.template_data
        template_size = request.template_size
        x, y, val  = process_partial_image_template(image_data, template_data, image_size, 
                                                template_size, image_start_index, image_end_index)
        message = image_processing_pb2.PartialImageTemplateResponse() 
        message.index_x = x
        message.index_y = y
        message.value = val
        return message   

def server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    image_processing_pb2_grpc.add_WholeImageTemplateProcessingServicer_to_server(WholeImageTemplateProcessingServicer(), server)
    image_processing_pb2_grpc.add_SingleImageTemplateProcessingServicer_to_server(SingleImageTemplateProcessingServicer(), server)
    image_processing_pb2_grpc.add_PartialImageTemplateProcessingServicer_to_server(PartialImageTemplateProcessingServicer(), server)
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
