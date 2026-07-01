# AI implementation

## Notes on choise of AI

Centernet [github](https://github.com/xingyizhou/CenterNet) is 5 years old and need deprecated software to run, which I found cumbersom to setup.
I have instead choosen to go with YOLO [github](https://github.com/ultralytics/ultralytics) [website](https://docs.ultralytics.com/datasets/detect/coco/) that is easily implemented

## Installation

Using a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
```

**Note**: There are [docker images](https://hub.docker.com/r/ultralytics/ultralytics) that may be good to have a look at.

## Dataset

I will make use of the "COCO" dataset, more precisely, the Detection validation 2017 data, since it is the smallest dataset.
Download instructions found on the [website](https://cocodataset.org/#download), and makes use of `gsutil` and **DOES NOT WORK**, instead following how this [forum](https://gist.github.com/mkocabas/a6177fc00315403d31572e17700d7fd9) does.

**Note**: I do not download the annotations, since we do not care about performance of the detector.

```bash
cd ../datasets
mkdir coco
cd coco
wget http://images.cocodataset.org/zips/val2017.zip
unzip val2017.zip
rm val2017.zip
```

### Making small data set for testing

This code copies 50 images to another directory, execute in the coco directory.

```none
datasets/
|-- coco/
    |-- val2017
    |-- smallval2017
```

```bash
mkdir -p "smallval2017" &&\
find "val2017" -maxdepth 1 -type f -iname "*.jpg" | \
head -n 50 | \
xargs -I{} cp {} "smallval2017"
```

## Index to category using YAML

```bash
cd coco
touch coco.yaml
nano coco.yaml
```

plz input:

```yaml
# Classes
names:
  0: person
  1: bicycle
  2: car
  3: motorcycle
  4: airplane
  5: bus
  6: train
  7: truck
  8: boat
  9: traffic light
  10: fire hydrant
  11: stop sign
  12: parking meter
  13: bench
  14: bird
  15: cat
  16: dog
  17: horse
  18: sheep
  19: cow
  20: elephant
  21: bear
  22: zebra
  23: giraffe
  24: backpack
  25: umbrella
  26: handbag
  27: tie
  28: suitcase
  29: frisbee
  30: skis
  31: snowboard
  32: sports ball
  33: kite
  34: baseball bat
  35: baseball glove
  36: skateboard
  37: surfboard
  38: tennis racket
  39: bottle
  40: wine glass
  41: cup
  42: fork
  43: knife
  44: spoon
  45: bowl
  46: banana
  47: apple
  48: sandwich
  49: orange
  50: broccoli
  51: carrot
  52: hot dog
  53: pizza
  54: donut
  55: cake
  56: chair
  57: couch
  58: potted plant
  59: bed
  60: dining table
  61: toilet
  62: tv
  63: laptop
  64: mouse
  65: remote
  66: keyboard
  67: cell phone
  68: microwave
  69: oven
  70: toaster
  71: sink
  72: refrigerator
  73: book
  74: clock
  75: vase
  76: scissors
  77: teddy bear
  78: hair drier
  79: toothbrush

```


## Test of installation

I have taken some test code into yolo_test.py

Go to the ai directory

```bash
python3 yolo_test.py
```

**Note**: The model gets downloaded the first time the scripts is run, ad a `yolo11n.pt` file, and is placed in the directory the scripts is running

**Note**: I cannot the the show to work, so i have set it to False
This should print out the result from the image.

```none
image 1/1 /home/jonas/EiT_collected/ai/../datasets/coco/smallval2017/000000045728.jpg: 480x640 1 fork, 90.8ms
Speed: 1.6ms preprocess, 90.8ms inference, 2.1ms postprocess per image at shape (1, 3, 480, 640)
```
