# Bi-directional Sign Language AI Communication System — SignBridge

## Overview
An AI-powered real-time communication bridge between hearing-impaired and hearing users, supporting **three communication modes**:

| Mode | Input | Output |
|------|-------|--------|
| Sign → Text | Webcam (hand gestures) | Text + Speech |
| Speech → Text | Microphone | Text |
| Text → Sign | Text / Phrases | Sign animations |

## Tech Stack
| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Hand Tracking | OpenCV + MediaPipe |
| Sign Recognition | LSTM (TensorFlow/Keras) |
| Speech Recognition | OpenAI Whisper |
| Text-to-Speech | pyttsx3 |
| API | Flask + Flask-CORS |
| Frontend | HTML5 + CSS3 + Vanilla JS |

## Project Structure
```
project for people/
├── app/
│   ├── main.py              # Flask application entry point
│   ├── routes/              # API blueprints
│   │   ├── sign_routes.py   # /api/sign-to-text/*
│   │   ├── speech_routes.py # /api/speech-to-text/*
│   │   └── text_routes.py   # /api/text-to-sign
│   └── utils/tts.py         # Text-to-speech helper
├── modules/
│   ├── sign_to_text/        # Hand landmark extraction + gesture recognition
│   ├── speech_to_text/      # Whisper-based transcription
│   └── text_to_sign/        # ASL dictionary mapper
├── scripts/
│   ├── collect_data.py      # Webcam dataset collection tool
│   ├── train_model.py       # LSTM model training
│   └── evaluate_model.py    # Accuracy + confusion matrix
├── frontend/
│   ├── index.html           # Single-page application
│   ├── styles.css           # Premium dark-mode design
│   ├── app.js               # Frontend logic
│   └── signs/               # Place sign GIF/image assets here
├── dataset/                 # Collected landmark .npy files (by label)
├── models/                  # Trained model + labels
├── config.py                # Central configuration
└── requirements.txt
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Collect data and train the sign model
```bash
# Collect 100 samples per sign
python scripts/collect_data.py --label "A" --samples 100
python scripts/collect_data.py --label "hello" --samples 100
# ... repeat for each sign

# Train the LSTM model
python scripts/train_model.py --epochs 50

# Evaluate accuracy
python scripts/evaluate_model.py
```

> **Without a trained model**, the app runs in **demo/heuristic mode** — all features except sign recognition accuracy work fully.

### 3. Run the application
```bash
python app/main.py
```

Open your browser at **http://localhost:5000**

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/api/status` | Module status |
| GET  | `/api/health` | Health check |
| POST | `/api/sign-to-text/frame` | Analyse a base64 video frame |
| GET  | `/api/sign-to-text/stream` | MJPEG webcam stream |
| POST | `/api/speech-to-text/transcribe` | Transcribe uploaded audio |
| POST | `/api/speech-to-text/record` | Record from server mic |
| POST | `/api/text-to-sign` | Convert text to sign sequence |
| GET  | `/api/text-to-sign/dictionary` | List all known signs |

## Configuration
Copy `.env.example` to `.env` to override defaults:
```bash
cp .env.example .env
```

## Adding Sign Assets
Place `.gif` or `.png` sign images in `frontend/signs/`.  
Filenames must match the dictionary entries in `modules/text_to_sign/converter.py`.

Free ASL resources: [Handspeak](https://www.handspeak.com) · [Lifeprint](https://www.lifeprint.com)
