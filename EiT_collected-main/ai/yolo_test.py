import cv2
from PIL import Image

import os

from ultralytics import YOLO

import yaml

#directory of yaml file
yaml_file = "../datasets/coco/coco.yaml"

with open(yaml_file, 'r') as file:
    data = yaml.safe_load(file)

names_dict = data.get("names", {})
names_array = [name for _, name in sorted(names_dict.items(), key=lambda x: int(x[0]))]


# get the first file from dataset
directory = "../datasets/coco/smallval2017/"
file_1 = directory + sorted(os.listdir(directory))[0]

# Make a list of all files in the directory with relative path
files = [directory + f for f in os.listdir(directory)]

# load the model
model = YOLO("yolo11n.pt")
# accepts all formats - image/dir/Path/URL/video/PIL/ndarray. 0 for webcam
#results = model.predict(source="0")
results = model.predict(source=file_1, show=False, )  # Display preds. Accepts all YOLO predict arguments
#results = model.predict(source=files, show=False)  # Display preds. Accepts all YOLO predict arguments

for result in results:
    for box in result.boxes.data.tolist():  # Each 'box' is a list of [x1, y1, x2, y2, confidence, class]
        x1, y1, x2, y2, confidence, class_id = box
        print(f"Bounding Box: ({x1}, {y1}), ({x2}, {y2})")
        print(f"Confidence: {confidence}")
        print(f"Class ID: {names_array[int(class_id)]}")
