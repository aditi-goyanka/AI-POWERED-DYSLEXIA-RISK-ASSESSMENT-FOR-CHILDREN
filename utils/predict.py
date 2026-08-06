from tensorflow.keras.models import load_model
from utils.preprocessing import preprocess_image

model = load_model("models/handwriting_cnn.h5")

def predict_handwriting(path):
    img = preprocess_image(path)

    pred = model.predict(img)[0][0]

    return float(pred)