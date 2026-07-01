from PIL import Image, ImageDraw
import numpy as np
import time
import math

import grpc
import image_processing_pb2
import image_processing_pb2_grpc
import asyncio

###
### Whole image template matching
###

def generate_images_grayscale_placed_square(img_width, img_height, square_size, i, j):
    img = Image.new('L', (img_width, img_height), 255)
    draw = ImageDraw.Draw(img)
    x0 = i
    y0 = j
    x1 = x0 + square_size - 1
    y1 = y0 + square_size - 1
    draw.rectangle([x0, y0, x1, y1], fill=0)
    return img


def generate_template_image(square_size):
    img = Image.new('L', (square_size, square_size), 0)
    return img

def whole_image_template_test():
    channel = grpc.insecure_channel('localhost:50051')
    stub = image_processing_pb2_grpc.WholeImageTemplateProcessingStub(channel)
    img_width = 100
    img_height = 100
    square_size = 10
    image = generate_images_grayscale_placed_square(img_width, img_height, square_size, 10, 20)
    template = generate_template_image(square_size)

    image_data = image.tobytes()
    template_data = template.tobytes()

    time_start = time.time()
    response = stub.ProcessWholeImageTemplate(image_processing_pb2.
                                         ImageTemplateRequest(image_data=image_data,
                                                              image_size = img_width,
                                                              template_data=template_data,
                                                              template_size = square_size 
                                                              ))
    time_stop = time.time()
    print(f"Time taken: {time_stop - time_start}")
    print(response.result)

    """ for i in range(img_width - square_size):
        for j in range(img_height - square_size):
            image = generate_images_grayscale_placed_square(img_width, img_height, square_size, i, j)
            image_data = image.tobytes()
            template_data = template.tobytes()
            response = stub.ProcessImageTemplate(image_processing_pb2.ImageTemplateRequest(image_data=image_data, template_data=template_data))
            print(response.result) """

###
### Single image template matching (when cropped image fits the template)
###


async def process_single_image_template(stub, image, template, img_width, square_size):
    answers = np.empty((img_width - square_size, img_width - square_size))
    for i in range(img_width - square_size):
        for j in range(img_width - square_size):
            subimage = image.crop((i, j, i+square_size, j+square_size))
            image_data = subimage.tobytes()
            template_data = template.tobytes()
            response = stub.ProcessSingleImageTemplate(image_processing_pb2.
                                            ImageTemplateRequest(image_data=image_data,
                                                                 image_size=square_size,
                                                                template_data=template_data,
                                                                template_size=square_size
                                                                ))
            answers[i, j] = response.result
    minimum = np.unravel_index(np.argmin(answers, axis=None), answers.shape)
    print(f"Best match is at position: x:{minimum[0]} y:{minimum[1]} value:{answers[minimum[0], minimum[1]]}")


async def single_image_template_test():
    channel = grpc.insecure_channel('localhost:50051')
    stub = image_processing_pb2_grpc.SingleImageTemplateProcessingStub(channel)
    img_width = 100
    img_height = 100
    square_size = 10
    image = generate_images_grayscale_placed_square(img_width, img_height, square_size, 10, 20)
    template = generate_template_image(square_size)

    time_start = time.time()
    process_single_image_template(stub, image, template, img_width, square_size)
    time_stop = time.time()
    print(f"Time taken: {time_stop - time_start}")


async def process_single_image_template_async(stub, image, template, img_width, square_size):
    tasks = []
    for i in range(img_width - square_size):
        for j in range(img_width - square_size):
            subimage = image.crop((i, j, i+square_size, j+square_size))
            image_data = subimage.tobytes()
            template_data = template.tobytes()
            tasks.append(stub.ProcessSingleImageTemplate(image_processing_pb2.
                                            ImageTemplateRequest(image_data=image_data,
                                                                 image_size=square_size,
                                                                template_data=template_data,
                                                                template_size=square_size
                                                                )))
    #start_time = time.time()
    responses = await asyncio.gather(*tasks)
    #stop_time = time.time()
    #print(f"Time taken: {stop_time - start_time}")
    # get minumum value of list with index of the minimum value
    minimum = min(enumerate(responses), key=lambda x: x[1].result)
    print(f"Best match is at position: x:{minimum[0] // (img_width - square_size)} y:{minimum[0] % (img_width - square_size)} value:{minimum[1].result}")


async def single_image_template_test_async():
    channel = grpc.aio.insecure_channel('localhost:50051')
    stub = image_processing_pb2_grpc.SingleImageTemplateProcessingStub(channel)
    img_width = 100
    img_height = 100
    square_size = 10
    image = generate_images_grayscale_placed_square(img_width, img_height, square_size, 10, 20)
    template = generate_template_image(square_size)

    time_start = time.time()
    await process_single_image_template_async(stub, image, template, img_width, square_size)
    time_stop = time.time()
    print(f"Time taken: {time_stop - time_start}")

###
### partial image template matching (when cropped images to have number of partial images equal number of servers)
###

async def process_partial_image_template(stub, image, template, img_width, square_size, number_of_segments):
    max_index = (img_width - square_size) * (img_width - square_size)
    segment_size = max_index // number_of_segments
    tasks = []
    for i in range(number_of_segments):
        start_index = math.floor(i * segment_size)
        end_index = math.floor((i+1) * segment_size)
        if end_index > max_index:
            end_index = max_index
        image_data = image.tobytes()
        template_data = template.tobytes()
        tasks.append(stub.ProcessPartialImageTemplate(image_processing_pb2.
                                            PartialImageTemplateRequest(image_data=image_data,
                                                                        image_size=img_width,
                                                                        template_data=template_data,
                                                                        template_size=square_size,
                                                                        start_index=start_index,
                                                                        end_index=end_index
                                                                        )))
    responses = await asyncio.gather(*tasks)
    #results = np.array([response.result for response in responses])
    #print(results)
    best_result = min(responses, key=lambda x: x.value)
    print(f"Best match is at position: x:{best_result.index_x} y:{best_result.index_y} value:{best_result.value}")
    

async def partial_image_template_test():
    channel = grpc.aio.insecure_channel('localhost:50051')
    stub = image_processing_pb2_grpc.PartialImageTemplateProcessingStub(channel)
    img_width = 100
    img_height = 100
    square_size = 10
    image = generate_images_grayscale_placed_square(img_width, img_height, square_size, 10, 20)
    template = generate_template_image(square_size)
    number_of_segments = 10

    time_start = time.time()
    await process_partial_image_template(stub, image, template, img_width, square_size, number_of_segments)
    time_stop = time.time()
    print(f"Time taken: {time_stop - time_start}")
        


if __name__ == "__main__":
    #whole_image_template_test()
    #single_image_template_test()
    #asyncio.run(single_image_template_test_async())
    asyncio.run(partial_image_template_test())


