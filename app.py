from datetime import datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
from flask import Flask, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from PIL import Image
from werkzeug.utils import secure_filename


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-before-deployment"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{INSTANCE_DIR / 'quiz.db'}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    results = db.relationship("QuizResult", backref="user", lazy=True)
    detections = db.relationship("ImageDetection", backref="user", lazy=True)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(120), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)


class QuizResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ImageDetection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    predicted_label = db.Column(db.String(120), nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


QUESTIONS = [
    {
        "topic": "Discord.py",
        "question_text": "Library Python apa yang digunakan untuk membuat bot Discord?",
        "option_a": "Flask",
        "option_b": "Discord.py",
        "option_c": "BeautifulSoup",
        "option_d": "NLTK",
        "correct_answer": "B",
    },
    {
        "topic": "Flask",
        "question_text": "Decorator Flask apa yang digunakan untuk membuat route halaman web?",
        "option_a": "@app.route",
        "option_b": "@bot.command",
        "option_c": "@db.model",
        "option_d": "@image.detect",
        "correct_answer": "A",
    },
    {
        "topic": "Flask-SQLAlchemy",
        "question_text": "Apa fungsi Flask-SQLAlchemy dalam aplikasi Flask?",
        "option_a": "Mengubah gambar menjadi teks",
        "option_b": "Menghubungkan model Python dengan database relasional",
        "option_c": "Menjalankan perintah bot Discord",
        "option_d": "Mengambil tag HTML dari website",
        "correct_answer": "B",
    },
    {
        "topic": "Computer Vision",
        "question_text": "Dalam deteksi gambar, confidence score berarti apa?",
        "option_a": "Ukuran gambar yang diunggah",
        "option_b": "Nama file gambar",
        "option_c": "Tingkat keyakinan model terhadap prediksi",
        "option_d": "Jumlah route Flask",
        "correct_answer": "C",
    },
    {
        "topic": "TensorFlow dan ImageAI",
        "question_text": "TensorFlow dan ImageAI sering digunakan untuk bidang apa?",
        "option_a": "Computer Vision dan kecerdasan buatan",
        "option_b": "Membuat template HTML saja",
        "option_c": "Mengelola session browser saja",
        "option_d": "Membuat query SQL manual saja",
        "correct_answer": "A",
    },
    {
        "topic": "BeautifulSoup",
        "question_text": "BeautifulSoup biasa digunakan untuk apa?",
        "option_a": "Membuat database relasional",
        "option_b": "Mengekstrak data dari dokumen HTML",
        "option_c": "Membuat bot Discord",
        "option_d": "Melatih model YOLO",
        "correct_answer": "B",
    },
    {
        "topic": "NLTK",
        "question_text": "NLTK paling erat hubungannya dengan topik apa?",
        "option_a": "Natural Language Processing",
        "option_b": "Routing URL Flask",
        "option_c": "Upload file statis",
        "option_d": "Deployment PythonAnywhere",
        "correct_answer": "A",
    },
]


def seed_questions():
    if Question.query.count() > 0:
        return

    for item in QUESTIONS:
        db.session.add(Question(**item))
    db.session.commit()


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def get_or_create_user(name):
    clean_name = name.strip() or "Peserta"
    user = User.query.filter_by(name=clean_name).first()
    if user is None:
        user = User(name=clean_name)
        db.session.add(user)
        db.session.commit()
    session["user_id"] = user.id
    return user


def user_high_score(user):
    if user is None:
        return 0
    result = (
        QuizResult.query.filter_by(user_id=user.id)
        .order_by(QuizResult.score.desc(), QuizResult.created_at.asc())
        .first()
    )
    return result.score if result else 0


def global_high_score():
    result = QuizResult.query.order_by(QuizResult.score.desc()).first()
    return result.score if result else 0


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def classify_with_optional_tensorflow(image_path):
    model_path = BASE_DIR / "model" / "keras_model.h5"
    labels_path = BASE_DIR / "model" / "labels.txt"
    if not model_path.exists() or not labels_path.exists():
        return None

    try:
        import tensorflow as tf
    except Exception:
        return None

    labels = [line.strip() for line in labels_path.read_text().splitlines() if line.strip()]
    model = tf.keras.models.load_model(model_path)
    image = Image.open(image_path).convert("RGB").resize((224, 224))
    array = np.asarray(image).astype("float32")
    array = (array / 127.5) - 1
    prediction = model.predict(np.expand_dims(array, axis=0), verbose=0)[0]
    index = int(np.argmax(prediction))
    label = labels[index] if index < len(labels) else f"Kelas {index + 1}"
    confidence = float(prediction[index] * 100)
    return label, round(confidence, 2)


def classify_image(image_path):
    tensorflow_result = classify_with_optional_tensorflow(image_path)
    if tensorflow_result:
        return tensorflow_result

    image = Image.open(image_path).convert("RGB").resize((160, 160))
    pixels = np.asarray(image).reshape(-1, 3)
    red, green, blue = pixels.mean(axis=0)
    brightness = pixels.mean()
    contrast = pixels.std()

    if brightness < 70:
        label = "Gambar gelap"
        confidence = min(98, 60 + (70 - brightness) * 0.5)
    elif brightness > 190:
        label = "Gambar terang"
        confidence = min(98, 55 + (brightness - 190) * 0.45)
    elif green > red * 1.12 and green > blue * 1.12:
        label = "Objek dominan hijau atau alam"
        confidence = min(98, 55 + (green - max(red, blue)) * 0.55)
    elif blue > red * 1.12 and blue > green * 1.08:
        label = "Objek dominan biru atau langit"
        confidence = min(98, 55 + (blue - max(red, green)) * 0.55)
    elif red > green * 1.12 and red > blue * 1.12:
        label = "Objek dominan merah atau hangat"
        confidence = min(98, 55 + (red - max(green, blue)) * 0.55)
    elif contrast > 70:
        label = "Gambar berkontras tinggi"
        confidence = min(95, 55 + (contrast - 70) * 0.45)
    else:
        label = "Gambar umum"
        confidence = 72.0

    return label, round(float(confidence), 2)


@app.context_processor
def inject_scores():
    user = get_current_user()
    return {
        "current_user": user,
        "current_user_high_score": user_high_score(user),
        "global_high_score": global_high_score(),
    }


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        get_or_create_user(request.form.get("name", "Peserta"))
        return redirect(url_for("quiz"))

    recent_results = QuizResult.query.order_by(QuizResult.created_at.desc()).limit(5).all()
    return render_template("index.html", recent_results=recent_results)


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    user = get_current_user()
    if user is None:
        return redirect(url_for("index"))

    questions = Question.query.order_by(Question.id.asc()).all()
    if request.method == "POST":
        score = 0
        for question in questions:
            submitted_answer = request.form.get(f"question_{question.id}")
            if submitted_answer == question.correct_answer:
                score += 1

        result = QuizResult(user_id=user.id, score=score, total_questions=len(questions))
        db.session.add(result)
        db.session.commit()
        return redirect(url_for("result", result_id=result.id))

    return render_template("quiz.html", questions=questions)


@app.route("/result/<int:result_id>")
def result(result_id):
    result_item = QuizResult.query.get_or_404(result_id)
    return render_template("result.html", result=result_item)


@app.route("/detect", methods=["GET", "POST"])
def detect():
    detection = None
    error = None

    if request.method == "POST":
        file = request.files.get("image")
        if file is None or file.filename == "":
            error = "Silakan pilih gambar terlebih dahulu."
        elif not allowed_file(file.filename):
            error = "Format file harus PNG, JPG, JPEG, atau WEBP."
        else:
            original_name = secure_filename(file.filename)
            extension = original_name.rsplit(".", 1)[1].lower()
            filename = f"{uuid4().hex}.{extension}"
            saved_path = UPLOAD_DIR / filename
            file.save(saved_path)

            label, confidence = classify_image(saved_path)
            user = get_current_user()
            detection = ImageDetection(
                user_id=user.id if user else None,
                filename=filename,
                predicted_label=label,
                confidence_score=confidence,
            )
            db.session.add(detection)
            db.session.commit()

    history = ImageDetection.query.order_by(ImageDetection.created_at.desc()).limit(8).all()
    return render_template("detect.html", detection=detection, error=error, history=history)


@app.route("/leaderboard")
def leaderboard():
    results = QuizResult.query.order_by(QuizResult.score.desc(), QuizResult.created_at.asc()).limit(10).all()
    detections = ImageDetection.query.order_by(ImageDetection.created_at.desc()).limit(10).all()
    return render_template("leaderboard.html", results=results, detections=detections)


@app.cli.command("init-db")
def init_db_command():
    db.create_all()
    seed_questions()
    print("Database siap digunakan.")


with app.app_context():
    db.create_all()
    seed_questions()


if __name__ == "__main__":
    app.run(debug=True)
