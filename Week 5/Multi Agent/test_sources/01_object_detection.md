# Test Source: Object Detection

## Detection outputs
An object detector predicts multiple bounding boxes. Each box contains x and y coordinates,
width and height, a class label, and a confidence score.

## Intersection over Union
IoU measures overlap between a predicted bounding box and a ground-truth box:

IoU = Area of Intersection / Area of Union

## Non-Maximum Suppression
Non-Maximum Suppression removes duplicate detections for the same object. It keeps the box
with the highest confidence and suppresses overlapping boxes with a lower confidence.
