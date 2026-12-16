# MediCare — IoT Smart Medicine Dispenser

An IoT-based smart medication reminder, lock-and-confirmation, and adherence tracking system built around an **ESP32** microcontroller, **SG90 Servo Motor**, **IR Sensor**, **3 Push Buttons**, **3 Slot LEDs**, **Passive Buzzer**, **0.96" I2C OLED Display (SSD1306)**, and a **Flask (Python)** monochrome web dashboard with JSON persistence.

## Features
- **Scheduled Dose Reminders:** Morning, Afternoon, and Night medication slots with IST (UTC+5:30) NTP time sync.
- **Physical Lock & Confirmation:** Unlocks via SG90 servo during the reminder window and confirms dose intake via push buttons or IR sensor.
- **OLED & Audio-Visual Alerts:** Displays live time, dose slot, and confirmation status on a 0.96" OLED screen along with LEDs and buzzer tone.
- **Monochrome Web Dashboard:** Black-and-white Flask dashboard to manage active/saved patient records, view adherence statistics, and inspect dose logs.
- **JSON Persistence:** Stores dose history (`medical_history.json`), active patient info (`patient_info.json`), and saved patient directory (`patient_records.json`).

## Hardware Pinout (ESP32)
- **SG90 Servo:** Signal -> `GPIO 13`, VCC -> `5V`, GND -> `GND`
- **IR Sensor:** OUT -> `GPIO 32`, VCC -> `3.3V / 5V`, GND -> `GND`
- **LEDs (Morning / Afternoon / Night):** `GPIO 25` / `GPIO 26` / `GPIO 27` (with `220Ω` resistors) -> `GND`
- **Passive Buzzer:** Positive -> `GPIO 4`, Negative -> `GND`
- **Push Buttons (Morning / Afternoon / Night):** `GPIO 18` / `GPIO 19` / `GPIO 23` -> `GND` (`INPUT_PULLUP`)
- **0.96" I2C OLED:** `SDA` -> `GPIO 21`, `SCK / SCL` -> `GPIO 22`, `VDD / VCC` -> `3.3V`, `GND` -> `GND`

## Local Setup & Run
1. Install Python dependencies:
   ```bash
   pip install flask

