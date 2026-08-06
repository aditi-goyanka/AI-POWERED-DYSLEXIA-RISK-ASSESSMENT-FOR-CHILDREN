import cv2
import os
import numpy as np

def generate(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    for img_name in os.listdir(input_folder):
        path = os.path.join(input_folder, img_name)

        img = cv2.imread(path, 0)

        if img is None:
            continue

        # ✅ FIX: make noise same type as image
        noise = np.random.randint(0, 50, img.shape, dtype=np.uint8)

        img = cv2.add(img, noise)

        rows, cols = img.shape
        M = cv2.getRotationMatrix2D((cols/2, rows/2), 10, 1)
        img = cv2.warpAffine(img, M, (cols, rows))

        cv2.imwrite(os.path.join(output_folder, img_name), img)

# Run for both languages
generate("dataset/handwriting/normal/english",
         "dataset/handwriting/dyslexic/english")

generate("dataset/handwriting/normal/hindi",
         "dataset/handwriting/dyslexic/hindi")

print(" Dyslexic dataset created successfully!")