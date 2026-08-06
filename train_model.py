import tensorflow as tf
from tensorflow.keras import layers, models
import os, cv2, numpy as np

data_dir = "dataset/handwriting"

X, y = [], []

for label in ["normal", "dyslexic"]:
    for lang in ["english","hindi"]:
        path = os.path.join(data_dir, label, lang)
        class_num = 0 if label=="normal" else 1

        for img in os.listdir(path):
            img_path = os.path.join(path, img)
            image = cv2.imread(img_path, 0)
            if image is None:
                continue

            image = cv2.resize(image, (64,64))
            X.append(image)
            y.append(class_num)

X = np.array(X)/255.0
X = X.reshape(-1,64,64,1)
y = np.array(y)

model = models.Sequential([
    layers.Conv2D(32,(3,3),activation='relu',input_shape=(64,64,1)),
    layers.MaxPooling2D(2,2),
    layers.Conv2D(64,(3,3),activation='relu'),
    layers.MaxPooling2D(2,2),
    layers.Flatten(),
    layers.Dense(64,activation='relu'),
    layers.Dense(1,activation='sigmoid')
])

model.compile(optimizer='adam',loss='binary_crossentropy',metrics=['accuracy'])
model.fit(X,y,epochs=10)

os.makedirs("models", exist_ok=True)
model.save("models/handwriting_cnn.h5")

print("Model trained and saved!")