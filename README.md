# AI Sound Reactor for Deaf 🔊

### An AI-powered IoT assistive device that translates environmental sounds and human speech into visual information.

<p align="center">
  <strong>LISTEN → UNDERSTAND → TRANSLATE → VISUALIZE</strong>
</p>

---

## 📌 Overview

**AI Sound Reactor for Deaf** is an IoT-based assistive technology project designed to help deaf and hard-of-hearing individuals become more aware of their auditory surroundings.

The system captures environmental audio using an INMP441 digital MEMS microphone connected to an ESP32. Audio is transmitted over Wi-Fi to a Python backend, where machine learning models process and interpret the incoming audio.

The recognized information is then transmitted back to the ESP32 and presented through an OLED display and visual alert mechanisms.

The project combines embedded systems, digital signal processing, machine learning, speech recognition and wireless communication into a single system.

## 🎯 Objectives

- Recognize and classify environmental sounds.
- Convert human speech into readable text.
- Provide visual notifications for important sounds.
- Improve environmental awareness for deaf and hard-of-hearing individuals.
- Develop an affordable and modular IoT solution.
- Keep computationally intensive AI processing on a dedicated backend.

---

## ⚙️ System Architecture

```text
       INMP441 MICROPHONE
               |
               v
          ESP32 BOARD
        (Audio Capture)
               |
               v
         Wi-Fi / WebSocket
               |
               v
       PYTHON BACKEND SERVER
               |
               v
       AUDIO PREPROCESSING
               |
               v
        MODE SELECTION
               |
        +------+------+
        |             |
        v             v
   SOUND CLASS.   SPEECH-TO-TEXT
        |             |
        v             v
   SOUND LABEL    TRANSCRIPTION
        |             |
        +------+------+
               |
               v
        RESULT HANDLER
               |
               v
       WEBSOCKET RESPONSE
               |
               v
             ESP32
               |
         +-----+-----+
         |           |
         v           v
        OLED     VISUAL ALERTS
```

## 🚀 Core Features

### 1. Environmental Sound Recognition

The system analyzes surrounding audio and identifies environmental sound categories using machine learning.

Potential detection categories include:

- Rain and thunder
- Birds and wildlife
- Wind
- Traffic and vehicles
- Water
- Human activity
- Alarms and other important sounds

The system will display the predicted sound category and its confidence score.

### 2. Speech-to-Text Recognition

A dedicated speech recognition pipeline converts nearby human speech into readable text.

The Python backend uses Whisper-based speech recognition through `faster-whisper`.

Recognized text is sent back to the ESP32 for display.

### 3. Visual Feedback System

The OLED acts as the primary information interface.

Planned visual feedback includes:

- Environmental sound labels.
- Speech transcription.
- Confidence scores.
- Operating mode.
- Connection status.
- Visual alerts for sudden loud sounds.

RGB lighting is planned as an additional attention mechanism.

### 4. Dual Operating Modes

| Mode | Function |
|---|---|
| Nature / Environment Mode | Recognizes environmental sounds |
| Speech Mode | Converts human speech into text |

---

## 🛠️ Hardware Requirements

| Component | Purpose |
|---|---|
| ESP32 Development Board | Main microcontroller |
| INMP441 MEMS Microphone | Digital audio acquisition |
| 1.3-inch OLED Display | Visual information output |
| RGB LED / LED Strip | Visual alerts (planned) |
| Jumper Wires | Hardware connections |
| Breadboard | Prototyping |

### Hardware Interfaces

- **INMP441:** I2S digital audio interface.
- **OLED:** Configured using the U8g2 library; exact display bus configuration should be verified against the firmware.
- **ESP32:** Wi-Fi connectivity and hardware control.

GPIO assignments and electrical connections should be documented alongside the finalized firmware.

---

## 💻 Software Stack

| Technology | Application |
|---|---|
| C++ / Arduino Framework | ESP32 firmware |
| Arduino IDE | Embedded development |
| Python | Backend development |
| NumPy | Numerical processing |
| WebSockets | Real-time communication |
| faster-whisper | Speech recognition |
| Machine Learning Models | Environmental sound classification |
| U8g2 | OLED display control |
| VS Code | Backend development |

### Development Architecture

The project follows a distributed architecture:

**ESP32 — Hardware Layer**

Responsible for microphone acquisition, Wi-Fi communication, OLED control and visual alerts.

**Python — Backend Layer**

Responsible for WebSocket communication, audio processing, model management and result delivery.

**ML — Intelligence Layer**

Responsible for environmental sound classification and speech recognition.

Computationally expensive inference currently runs on the connected computer rather than directly on the ESP32.

---

## 📂 Project Structure

```text
AI-Sound-Reactor/
│
├── ESP32_Firmware/
│   └── ESP32_Firmware.ino
│
├── Backend/
│   ├── server.py
│   ├── config.py
│   ├── requirements.txt
│   ├── .env
│   │
│   ├── audio/
│   │   ├── recorder.py
│   │   ├── preprocessing.py
│   │   └── feature_extraction.py
│   │
│   ├── ml/
│   │   ├── sound_classifier.py
│   │   ├── speech_recognition.py
│   │   └── model_loader.py
│   │
│   ├── communication/
│   │   └── websocket_handler.py
│   │
│   └── models/
│
├── datasets/
│
├── MASTER_PROJECT_CONTEXT.md
├── README.md
└── .gitignore
```

---

## 🔧 Installation & Setup

### Prerequisites

- Python installed on your computer.
- Arduino IDE.
- ESP32 board support installed in Arduino IDE.
- ESP32 and computer connected to the same Wi-Fi network.
- INMP441 microphone and OLED connected to the ESP32.

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd AI-Sound-Reactor
```

### 2. Set Up Python Environment

Navigate to the backend:

```bash
cd Backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure the Backend

Configure the server using the local configuration or environment variables.

Current communication configuration:

```text
HOST = 0.0.0.0
PORT = 8765
```

The ESP32 must connect to the computer's local network IP address, not `0.0.0.0`.

Keep Wi-Fi credentials and other sensitive information outside version control.

### 4. Start the Python Server

From the Backend directory:

```bash
python server.py
```

The server should start listening for ESP32 connections.

### 5. Configure ESP32

1. Open `ESP32_Firmware/ESP32_Firmware.ino` in Arduino IDE.
2. Configure the Wi-Fi SSID and password.
3. Set the computer's local IP address and WebSocket port.
4. Verify the microphone and OLED GPIO assignments.
5. Select the correct ESP32 board and COM port.
6. Compile and upload the firmware.

### 6. Run the Device

Once the backend is running and ESP32 is connected to the same network, the device should establish a WebSocket connection and begin transmitting audio.

---

## 🧠 Machine Learning Approach

The project uses separate inference pipelines for environmental sound classification and speech recognition.

### Environmental Sound Classification

Potential model and dataset choices:

- YAMNet
- AudioSet
- ESC-50
- UrbanSound8K

The final model will be selected based on real-world performance, classification reliability and inference latency.

### Speech Recognition

The speech recognition pipeline uses:

- Whisper architecture.
- faster-whisper implementation.
- Audio preprocessing and transcription.

The objective is to provide readable speech transcription with practical response times.

---

## 📊 Development Progress

### Completed / Tested

- [x] ESP32 initialization.
- [x] Serial communication.
- [x] OLED initialization using U8g2.
- [x] Wi-Fi connectivity.
- [x] Python WebSocket server.
- [x] ESP32-to-Python audio transmission.
- [x] Audio recording and WAV testing.
- [x] Initial environmental sound classification experiments.
- [x] Initial faster-whisper speech recognition experiments.
- [x] Modular project directory creation.

### In Development

- [ ] Stable continuous audio streaming.
- [ ] Final environmental sound classification pipeline.
- [ ] Speech recognition backend integration.
- [ ] Two-way WebSocket communication.
- [ ] OLED recognition results.
- [ ] Dual-mode interface.
- [ ] RGB visual alerts.

### Future Improvements

- [ ] Improved environmental sound detection accuracy.
- [ ] Voice activity detection.
- [ ] Reduced inference latency.
- [ ] Better noise handling.
- [ ] Portable power supply.
- [ ] Compact enclosure.
- [ ] Real-world testing and benchmarking.

---

## 🔬 Future Scope

The architecture is designed to support additional capabilities.

Possible extensions:

- Emergency siren detection.
- Smoke and fire alarm recognition.
- Doorbell and knocking detection.
- Vehicle horn recognition.
- Improved multi-speaker transcription.
- Multilingual speech recognition.
- Personalized sound notifications.
- On-device inference for selected lightweight models.

These are potential extensions, not currently implemented features.

---

## 🔐 Security & Reliability

- Wi-Fi credentials must not be committed to GitHub.
- Audio should be processed responsibly, with user privacy in mind.
- Communication failures should be handled gracefully.
- Confidence filtering should prevent misleading predictions.
- The system should distinguish between unknown sounds and confidently recognized sounds.

---

## 👨‍💻 Development Philosophy

The project follows a modular engineering approach.

- Hardware acquisition and AI inference remain separate.
- Individual components are tested before integration.
- Models are evaluated using actual recordings.
- Predictions must come from real model inference.
- Existing working hardware configurations should be preserved.
- Features should be developed incrementally.

The objective is to build a working assistive technology prototype, not simply a collection of disconnected demonstrations.

---

## 🌟 Vision

**AI Sound Reactor for Deaf** aims to bridge the gap between auditory information and visual accessibility.

By combining affordable embedded hardware with modern machine learning, the project explores how everyday environmental sounds and human conversations can become accessible through an intelligent, compact device.

**Listen. Understand. Translate. Visualize.**

---

*Project developed as an IoT, Machine Learning and Assistive Technology initiative.*