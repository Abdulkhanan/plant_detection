from flask import Flask, render_template, request, jsonify
from keras.models import load_model
from keras.preprocessing import image
import numpy as np
import json
import os
import cv2
import gdown  # untuk download model dari Google Drive

app = Flask(__name__)

# =======================
# 1️⃣ DOWNLOAD & LOAD MODEL
# =======================
def download_model():
    model_path = "best_model.h5"
    if not os.path.exists(model_path):
        # Ganti file_id dengan ID file Google Drive kamu
        file_id = "YOUR_FILE_ID_HERE"
        url = f"https://drive.google.com/uc?id={file_id}"
        print("Downloading model from Google Drive...")
        gdown.download(url, model_path, quiet=False)
    return model_path

model_path = download_model()
model = load_model(model_path)

# Load class indices
with open('class_indices.json', 'r') as f:
    class_indices = json.load(f)
classes = [v for k, v in sorted(class_indices.items(), key=lambda x: int(x[0]))]

# =======================
# 2️⃣ DATA PENYAKIT
# =======================
penyakit_info = {
    "Tomato_Bacterial_spot": {
        "nama": "<b>Bacterial Spot</b>",
        "deskripsi": "Disebabkan oleh bakteri <i>Xanthomonas campestris</i> pv. <i>vesicatoria</i>. Menyebabkan bercak kecil berwarna gelap pada daun, batang, dan buah.",
        "solusi": "Gunakan benih sehat, hindari penyiraman dari atas, dan semprot bakterisida berbasis tembaga."
    },
    "Tomato_Early_blight": {
        "nama": "<b>Early Blight</b>",
        "deskripsi": "Disebabkan oleh jamur <i>Alternaria solani</i>. Gejala awal berupa bercak coklat tua dengan lingkaran konsentris pada daun tua.",
        "solusi": "Buang daun terinfeksi, lakukan rotasi tanaman, dan gunakan fungisida yang sesuai."
    },
    "Tomato_Late_blight": {
        "nama": "<b>Late Blight</b>",
        "deskripsi": "Disebabkan oleh <i>Phytophthora infestans</i>. Bercak air pada daun cepat berubah menjadi coklat kehitaman dan bisa menyebar ke buah.",
        "solusi": "Gunakan varietas tahan, semprot fungisida tembaga, dan hindari kondisi lembap berlebihan."
    },
    "Tomato_Leaf_Mold": {
        "nama": "<b>Leaf Mold</b>",
        "deskripsi": "Disebabkan oleh jamur <i>Cladosporium fulvum</i>. Menyebabkan bercak kekuningan di permukaan atas daun dan lapisan jamur berwarna hijau zaitun di bawahnya.",
        "solusi": "Tingkatkan sirkulasi udara, kurangi kelembapan, dan gunakan fungisida preventif."
    },
    "Tomato_Septoria_leaf_spot": {
        "nama": "<b>Septoria Leaf Spot</b>",
        "deskripsi": "Disebabkan oleh <i>Septoria lycopersici</i>. Menimbulkan bercak kecil abu-abu dengan tepi gelap pada daun bagian bawah.",
        "solusi": "Buang daun yang terinfeksi, hindari percikan air ke daun, dan gunakan fungisida berbasis tembaga."
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "nama": "<b>Two-Spotted Spider Mite</b>",
        "deskripsi": "Serangan tungau <i>Tetranychus urticae</i> menyebabkan daun berubah kekuningan dan tampak bercak halus seperti jaring.",
        "solusi": "Semprot air di bawah daun untuk mengurangi populasi tungau dan gunakan akarisida bila perlu."
    },
    "Tomato__Target_Spot": {
        "nama": "<b>Target Spot</b>",
        "deskripsi": "Disebabkan oleh <i>Corynespora cassiicola</i>. Menyebabkan bercak coklat dengan pola konsentris seperti target di daun.",
        "solusi": "Buang daun yang terinfeksi dan gunakan fungisida berbahan aktif klorotalonil atau mankozeb."
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "nama": "<b>Tomato Yellow Leaf Curl Virus (TYLCV)</b>",
        "deskripsi": "Disebabkan oleh virus yang ditularkan oleh kutu kebul (<i>Bemisia tabaci</i>). Daun menggulung ke atas, menguning, dan pertumbuhan tanaman terhambat.",
        "solusi": "Kendalikan vektor (kutu kebul), gunakan mulsa perak, dan tanam varietas tahan virus."
    },
    "Tomato__Tomato_mosaic_virus": {
        "nama": "<b>Tomato Mosaic Virus (ToMV)</b>",
        "deskripsi": "Virus ini menyebabkan daun belang hijau tua dan muda, mengeriting, dan pertumbuhan kerdil.",
        "solusi": "Gunakan benih bebas virus, sanitasi alat pertanian, dan hindari kontak tanaman sehat dengan tanaman terinfeksi."
    },
    "Tomato_healthy": {
        "nama": "<b>Tanaman Sehat</b>",
        "deskripsi": "Daun hijau segar tanpa bercak, batang kokoh, dan buah berkembang normal.",
        "solusi": "Pertahankan pola penyiraman dan pemupukan seimbang, serta lakukan pengecekan rutin."
    }
}

# =======================
# 3️⃣ CEK DAUN TOMAT
# =======================
def is_tomato_leaf(img_path):
    img = cv2.imread(img_path)
    if img is None:
        return False

    img = cv2.resize(img, (256, 256))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    lower_color = np.array([10, 20, 20])
    upper_color = np.array([95, 255, 255])

    mask = cv2.inRange(hsv, lower_color, upper_color)
    color_ratio = cv2.countNonZero(mask) / (img.shape[0] * img.shape[1])

    if color_ratio < 0.05:
        return False

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        cnt = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = w / h
    else:
        return False

    if not (0.3 < aspect_ratio < 2.0):
        return False

    return True

# =======================
# 4️⃣ PREDIKSI GAMBAR
# =======================
def predict_image(img_path):
    img = image.load_img(img_path, target_size=(256, 256))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    prediction = model.predict(img_array)
    class_idx = np.argmax(prediction)
    confidence = np.max(prediction)
    predicted_class = classes[class_idx]
    return predicted_class, confidence

# =======================
# 5️⃣ ROUTES FLASK
# =======================
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/pembelajaran')
def pembelajaran():
    return render_template('pembelajaran.html')

@app.route('/materi')
def materi():
    return render_template('materi.html')

@app.route('/kuis')
def kuis():
    return render_template('kuis.html')

@app.route('/info')
def info():
    return render_template('info.html')

@app.route('/scan')
def scan():
    return render_template('scan.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files['file']
        filename = file.filename.lower()

        allowed_ext = ('.jpg', '.jpeg', '.png')
        if not filename.endswith(allowed_ext):
            return jsonify({
                "penyakit": "<b>Format Tidak Didukung</b>",
                "deskripsi": "Hanya file dengan format .jpg, .jpeg, atau .png yang diperbolehkan.",
                "solusi": "-",
                "confidence": "0%"
            })

        upload_folder = 'static/uploads'
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        if not is_tomato_leaf(filepath):
            return jsonify({
                "penyakit": "<b>Non-Tomato Leaf</b>",
                "deskripsi": "Gambar ini bukan daun tomat.",
                "solusi": "-",
                "confidence": "0%"
            })

        pred_class, conf = predict_image(filepath)
        info = penyakit_info.get(pred_class, {
            "nama": pred_class,
            "deskripsi": "-",
            "solusi": "-"
        })

        result = {
            "penyakit": info["nama"],
            "deskripsi": info["deskripsi"],
            "solusi": info["solusi"],
            "confidence": f"{conf*100:.2f}%"
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(debug=True)
