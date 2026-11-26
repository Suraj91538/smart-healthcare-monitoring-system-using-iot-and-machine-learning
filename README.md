# Smart Healthcare Monitoring System Using IoT and Machine Learning

A runnable academic software prototype with a Flask dashboard, SQLite storage, simulated IoT readings, and a Random Forest demonstration classifier.

## Important scope and safety note
- This first version uses **simulated sensor readings** or manually entered values. It is not connected to ESP32 or physical sensors.
- The classifier is trained on **synthetic demonstration data** using illustrative threshold-based labels. Its reported test accuracy is not evidence of medical performance.
- This application is for academic software demonstration only. It is not a medical device, diagnosis tool, or emergency alert service. Do not use it to make healthcare decisions.

## Features
- Patient registration (name and age)
- Simulated vital readings: heart rate, body temperature, SpO2
- Manual reading entry
- Random Forest demo classification (Normal / Abnormal)
- SQLite storage and reading history
- Recent trend chart
- Basic abnormal-reading flag

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP file.
3. Open Command Prompt in the extracted project folder.
4. Create and activate a virtual environment:

   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bat
   pip install -r requirements.txt
   ```

6. Start the application:

   ```bat
   python app.py
   ```

7. Open this address in your browser:

   http://127.0.0.1:5000

## Run on macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

## Demo steps
1. Register a patient.
2. Enter a patient name in Live Monitoring.
3. Click **Generate sensor reading** to create a simulated reading.
4. Or click **Enter manually**, enter values, and select **Analyze reading**.
5. View the saved readings and trend chart.

## API endpoints
- `GET /api/readings` — latest 30 readings
- `POST /api/readings` — save a manual reading. JSON: `{"patient_name":"Demo Patient","heart_rate":78,"temperature":36.8,"spo2":97}`
- `POST /api/simulate` — generate one simulated reading. JSON: `{"patient_name":"Demo Patient"}`
- `POST /api/patients` — add patient. JSON: `{"name":"Asha","age":30}`
- `GET /api/summary` — recent chart data

## Current implementation status
Implemented in this prototype: dashboard, patient registration, manual and simulated readings, SQLite persistence, demo Random Forest classification, abnormal flags, reading history, and chart.

Not implemented yet: physical sensor integration, ESP32 firmware, secure authentication/authorization, cloud deployment, SMS/email notifications, clinically validated model, and medical-device validation.

## Suggested hardware integration (next phase)
- ESP32 development board
- MAX30102 for pulse/SpO2 (validate readings against a suitable reference device)
- Temperature sensor suitable for the intended measurement method
- Wi-Fi connection to a secured backend endpoint

Do not describe hardware as implemented until it has been connected and tested.
