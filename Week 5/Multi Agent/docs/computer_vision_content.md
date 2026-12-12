# Computer Vision - Course Content

## 1. Introduction to Computer Vision
Computer vision is the field of AI that enables computers to understand images and videos. Common tasks:
- **Image classification:** give one label to the whole image (e.g. "cat").
- **Object detection:** find objects and draw a bounding box around each one with a label.
- **Image segmentation:** label every pixel. *Semantic* segmentation labels classes; *instance* segmentation separates each object.
- **Face recognition:** identify who a face belongs to.
- **Optical character recognition (OCR):** read text from images.

## 2. Digital Images
- An image is a grid of **pixels**. Each pixel stores intensity values.
- A **grayscale** image has 1 channel with values 0 (black) to 255 (white) when stored in 8 bits.
- A **color (RGB)** image has 3 channels: red, green, blue. Its shape is height x width x 3.
- **Resolution** is the number of pixels (width x height). More pixels means more detail and more memory.
- **Normalization** rescales pixel values (e.g. dividing by 255 to get 0-1) so models train more easily.

## 3. Image Processing Basics
- **Filtering / convolution:** slide a small matrix (a *kernel*) over the image and compute a weighted sum at each position.
- **Blurring (smoothing):** averages neighbouring pixels to reduce noise. A Gaussian blur gives more weight to the center.
- **Thresholding:** turns a grayscale image into black and white by comparing each pixel to a value.
- **Histogram equalization:** spreads pixel intensities to improve contrast.
- **Resizing and cropping:** change image size or select a region.

## 4. Edge and Feature Detection
- An **edge** is a sharp change in intensity, usually the boundary of an object.
- **Sobel filter:** detects edges using horizontal and vertical gradients.
- **Canny edge detector:** steps are noise reduction, gradient calculation, non-maximum suppression, and hysteresis thresholding. It gives thin, clean edges.
- **Features** are distinctive points or patterns (corners, blobs). Examples: Harris corners, SIFT, ORB.
- Features are used for image matching, stitching panoramas, and tracking.

## 5. Convolutional Neural Networks (CNNs)
- A CNN learns its filters from data instead of using hand-made kernels.
- **Convolution layer:** applies learned kernels and produces *feature maps*. Early layers find edges, deeper layers find shapes and objects.
- **Stride:** how many pixels the kernel moves each step. **Padding:** adding border pixels to keep the output size.
- **Activation function (ReLU):** sets negative values to 0 and adds non-linearity.
- **Pooling layer:** reduces size. *Max pooling* keeps the largest value in each window.
- **Fully connected layer:** at the end, turns features into class scores. **Softmax** converts scores to probabilities that sum to 1.
- Output size of a convolution: (N - F + 2P) / S + 1, where N is input size, F kernel size, P padding, S stride.

## 6. Training a Model
- **Dataset split:** training set (learn), validation set (tune), test set (final evaluation).
- **Loss function:** measures the error. Cross-entropy is used for classification.
- **Optimizer:** updates weights to reduce the loss (e.g. SGD, Adam). **Learning rate** controls the step size.
- **Epoch:** one full pass over the training data. **Batch size:** number of images per update.
- **Overfitting:** the model does well on training data but poorly on new data. **Underfitting:** the model is too simple to learn the pattern.
- Fixes for overfitting: more data, data augmentation, dropout, early stopping, a smaller model.
- **Data augmentation:** create new training images by flipping, rotating, cropping, or changing brightness.

## 7. Famous Architectures and Transfer Learning
- **LeNet:** early CNN for handwritten digits.
- **AlexNet (2012):** won ImageNet and started the deep learning boom in vision.
- **VGG:** uses many small 3x3 convolutions.
- **ResNet:** uses *skip connections* so very deep networks can be trained.
- **Vision Transformer (ViT):** splits an image into patches and processes them with a transformer.
- **Transfer learning:** start from a model pre-trained on a large dataset (such as ImageNet) and fine-tune it on a small dataset. It saves time and needs less data.

## 8. Object Detection
- A detection result is a **bounding box** (x, y, width, height), a class label, and a confidence score.
- **IoU (Intersection over Union):** overlap area of two boxes divided by their union area. Used to compare a predicted box with the true box.
- **Non-Maximum Suppression (NMS):** removes duplicate boxes for the same object by keeping the highest-confidence one.
- **Two-stage detectors** (e.g. Faster R-CNN): first propose regions, then classify them. More accurate, slower.
- **One-stage detectors** (e.g. YOLO, SSD): predict boxes and classes in one pass. Faster, good for real time.

## 9. Evaluation Metrics
- **Accuracy:** correct predictions divided by all predictions.
- **Precision:** of everything predicted positive, how much was really positive.
- **Recall:** of everything really positive, how much did the model find.
- **F1-score:** the harmonic mean of precision and recall.
- **Confusion matrix:** table of true vs predicted classes.
- **mAP (mean Average Precision):** standard metric for object detection.
- Accuracy can be misleading on imbalanced data (e.g. 99% negative images).

## 10. Applications and Ethics
- Applications: medical imaging, self-driving cars, face unlock, quality inspection in factories, agriculture, document scanning.
- Ethical issues: privacy and surveillance, **bias** when training data does not represent all groups, and wrong decisions in high-risk uses.
- Good practice: use diverse data, test across groups, and keep a human in the loop for critical decisions.
