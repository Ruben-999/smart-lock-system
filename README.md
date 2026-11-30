# Smart Lock System

A door lock that opens with **face recognition**, combined with an **intrusion alarm** that calls your phone.
A Raspberry Pi 4 recognizes who is at the door and drives a solenoid lock; an Arduino UNO watches the room with a
PIR sensor and calls through a GSM module. The two talk through light: when the lock grants access it turns on an
LED, and an LDR on the alarm side catches it through an **interrupt** and silences the alarm.

> Final vocational project (PAP) of the Electronics, Telecommunications and Computers course at Colégio de Gaia,
> developed during my training at ISPGAYA (2023/24). **Graded 20/20.** The UI messages are in Portuguese.

<p align="center">
  <img src="docs/images/prototype-front.jpg" height="300" alt="Prototype door, front" />
  <img src="docs/images/prototype-back.jpg" height="300" alt="Prototype door, back with the electronics" />
</p>

## How it works

**Smart lock (Raspberry Pi 4, Python)**
1. The LCD asks the person to stand in front of the door; frames from the USB camera are scanned with OpenCV.
2. Each detected face is encoded (128-d embedding, `face_recognition`/dlib) and compared with the trained encodings.
3. **Authorized** → the relay opens the solenoid lock and an LED turns on for 5 s, the LCD greets the person by name.
   **Unknown** → the LCD warns the person to leave.
4. Either way, a WhatsApp notification with the date and time is sent to the owner.

**Alarm (Arduino UNO, C++)**
- A PIR sensor triggers the buzzer and red LED and makes a phone call through a **SIM800L** GSM module (AT commands).
- An LDR wired to an **external interrupt** (`RISING`) detects the lock's LED and silences the alarm for 6 s.
- A second LDR turns on a light when it gets dark.

<p align="center">
  <img src="docs/images/face-recognition.jpg" width="420" alt="Face recognition running" />
</p>

## Hardware

| Part | Role |
|---|---|
| Raspberry Pi 4 + USB camera | Face detection and recognition |
| 12 V solenoid lock + 5 V relay module | Lock actuator |
| 16×2 LCD with I²C backpack (PCF8574) | User messages |
| Arduino UNO | Alarm controller |
| PIR sensor, buzzer, LEDs | Intrusion detection and signalling |
| SIM800L GSM module + LM2596 step-down | Phone call on intrusion |
| 2 × LDR | Lock → alarm link (interrupt) and night light |
| Custom interface PCB | Connects the LDRs and PIR to the Arduino |

The interface PCB was designed in DipTrace, then CNC-milled and hand-soldered:

<p align="center">
  <img src="docs/images/lock-circuit.jpg" width="420" alt="Lock wiring" />
  <img src="docs/images/alarm-circuit.jpg" width="320" alt="Alarm wiring" />
</p>
<p align="center">
  <img src="docs/images/pcb-design.jpg" width="320" alt="PCB design" />
  <img src="docs/images/pcb-result.jpg" width="420" alt="Finished PCB" />
</p>

## Repository structure

```
raspberry-pi/
  capture_faces.py   # take 15–20 photos per person into dataset/<name>/
  train_model.py     # compute face encodings -> encodings.pickle
  smart_lock.py      # main program: recognition, lock, LCD, notifications
  send_message.py    # WhatsApp notification (pywhatkit)
arduino/alarm/
  alarm.ino          # PIR alarm, GSM call, LDR interrupt
```

## Running

On the Raspberry Pi (with OpenCV and dlib installed):

```bash
pip install -r raspberry-pi/requirements.txt
cd raspberry-pi
mkdir -p dataset/<name> && python3 capture_faces.py <name>
python3 train_model.py
export WHATSAPP_TO=+3519XXXXXXXX
python3 smart_lock.py
```

Upload `arduino/alarm/alarm.ino` to the Arduino UNO after setting `ALERT_PHONE`.

## Notes

- The code was recovered from the appendix of the project report. Compared with the original, the only changes are
  syntax fixes from the copy (indentation, broken string literals), the LED pin setup that was missing, and the
  phone numbers moved out of the code.
- Known limitation: in the alarm, the SIM800L software serial uses pin 2 for TX, the same pin as the LDR interrupt.
  A cleaner design would move the GSM module to other pins (e.g. 7/8) and keep pin 2 for the interrupt.
