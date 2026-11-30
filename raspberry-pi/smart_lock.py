"""Smart lock: face recognition on a Raspberry Pi 4.

Waits for a face in front of the door, compares it with the trained encodings
(encodings.pickle, produced by train_model.py) and:
  - authorized face -> unlocks the solenoid lock and turns on the LED for 5 s;
  - unknown face    -> shows a warning on the LCD.
In both cases a WhatsApp notification is sent through send_message.py.
"""
import RPi.GPIO as GPIO
import cv2
import face_recognition
import imutils
import pickle
import time
from RPLCD import i2c
from time import sleep
import subprocess
from imutils.video import VideoStream
from imutils.video import FPS

# GPIO (BCM numbering)
LED = 14          # "flash" LED, also read by the alarm's LDR
Fechadura = 17    # relay that drives the solenoid lock

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(Fechadura, GPIO.OUT)
GPIO.setup(LED, GPIO.OUT)
GPIO.output(Fechadura, GPIO.LOW)
GPIO.output(LED, GPIO.LOW)

# 16x2 LCD over I2C (PCF8574 backpack)
lcdmode = 'i2c'
cols = 16
rows = 2
charmap = 'A00'
i2c_expander = 'PCF8574'
address = 0x27
port = 1
lcd = i2c.CharLCD(i2c_expander, address, port=port, charmap=charmap, cols=cols, rows=rows)

currentname = "Desconhecido"
encodingsP = "encodings.pickle"

print("[INFO] loading encodings + face detector...")
data = pickle.loads(open(encodingsP, "rb").read())
vs = VideoStream(src=0, framerate=10).start()
time.sleep(2.0)
fps = FPS().start()


def escrever_mensagem_aguarde():
    lcd.clear()
    lcd.write_string('Por favor Aguarde')
    lcd.crlf()
    for x in range(12, -1, -1):
        lcd.write_string(f'{x:2d}   ')
        sleep(1)
        lcd.crlf()
        lcd.write_string('Por favor Aguarde')


def enviar_mensagem(texto):
    lcd.clear()
    lcd.write_string('A Enviar Mensagem!')
    with open("/tmp/mensagem.txt", "w") as f:
        f.write(texto)
    sleep(3)
    subprocess.run(["python3", "send_message.py"])


while True:
    lcd.clear()
    lcd.write_string('Coloque-se em')
    lcd.crlf()
    lcd.write_string('frente da porta')

    # Wait until a face is detected
    while True:
        frame = vs.read()
        if frame is None:
            print("Erro ao capturar o frame. Verifique a conexão da câmera.")
            continue
        try:
            frame = imutils.resize(frame, width=500)
        except Exception as e:
            print(f"Erro ao redimensionar o frame: {e}")
            continue
        boxes = face_recognition.face_locations(frame)
        if len(boxes) > 0:
            break
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            fps.stop()
            print("[INFO] elasped time: {:.2f}".format(fps.elapsed()))
            print("[INFO] approx. FPS: {:.2f}".format(fps.fps()))
            cv2.destroyAllWindows()
            vs.stop()
            exit()

    encodings = face_recognition.face_encodings(frame, boxes)
    names = []
    for encoding in encodings:
        matches = face_recognition.compare_faces(data["encodings"], encoding)
        name = "Desconhecido"
        if True in matches:
            # Vote: the known person with the most matching encodings wins
            matchedIdxs = [i for (i, b) in enumerate(matches) if b]
            counts = {}
            for i in matchedIdxs:
                name = data["names"][i]
                counts[name] = counts.get(name, 0) + 1
            name = max(counts, key=counts.get)

            if currentname != name:
                currentname = name
                print(currentname)
            else:
                lcd.clear()
                lcd.write_string('Face Autorizada')
                lcd.crlf()
                lcd.write_string("Bem Vindo " + currentname + "!")
                GPIO.output(Fechadura, GPIO.HIGH)
                GPIO.output(LED, GPIO.HIGH)
                print("Porta Destrancada")
                sleep(5)
                GPIO.output(Fechadura, GPIO.LOW)
                GPIO.output(LED, GPIO.LOW)
                print("Porta Trancada")
                enviar_mensagem(f"Face Autorizada! Bem Vindo {currentname}\n"
                                f"Data e hora: {time.strftime('%d/%m/%Y %H:%M:%S')}")
        else:
            lcd.clear()
            lcd.write_string('Face Proibida')
            lcd.crlf()
            lcd.write_string('Saia deste Local')
            sleep(5)
            enviar_mensagem("Face proibida detectada!\n"
                            "Foi detectada e proibida a passagem de alguém desconhecido\n"
                            f"Data e hora: {time.strftime('%d/%m/%Y %H:%M:%S')}")
        names.append(name)

    for ((top, right, bottom, left), name) in zip(boxes, names):
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 225), 2)
        y = top - 15 if top - 15 > 15 else top + 15
        cv2.putText(frame, name, (left, y), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 255, 255), 2)

    cv2.imshow("Facial Recognition is Running", frame)
    key = cv2.waitKey(1) & 0xFF
    escrever_mensagem_aguarde()
    if key == ord("q"):
        break
    fps.update()

fps.stop()
print("[INFO] elasped time: {:.2f}".format(fps.elapsed()))
print("[INFO] approx. FPS: {:.2f}".format(fps.fps()))
cv2.destroyAllWindows()
vs.stop()
GPIO.cleanup()
