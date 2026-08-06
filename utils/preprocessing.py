import cv2
import numpy as np

# -------- IMAGE PREPROCESSING --------
def preprocess_image(path):
    # Read image
    img = cv2.imread(path)

    if img is None:
        raise ValueError("Image not found")

    # Convert to grayscale
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Resize
    img = cv2.resize(img, (64, 64))

    # Remove noise (blur)
    img = cv2.GaussianBlur(img, (3,3), 0)

    # Normalize
    img = img / 255.0

    # Reshape for CNN
    img = img.reshape(1, 64, 64, 1)

    return img


# -------- FEATURE EXTRACTION (OPTIONAL ANN/SVM) --------
def extract_features(path):
    img = cv2.imread(path, 0)

    if img is None:
        raise ValueError("Image not found")

    mean = np.mean(img)
    std = np.std(img)

    return np.array([[mean, std, 0.5, 0.3, 0.2]])