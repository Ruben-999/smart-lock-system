// Intrusion alarm (Arduino UNO)
// - PIR detects movement -> buzzer + red LED and a phone call through the SIM800L GSM module
// - No movement          -> green LED
// - LDR interrupt: when the smart lock's LED turns on (authorized face), the alarm is
//   silenced for 6 s so the authorized person can come in
// - Second LDR (analog) turns on a light when it gets dark

#include <SoftwareSerial.h>

#define ALERT_PHONE "+3519XXXXXXXX"   // number to call when an intrusion is detected

SoftwareSerial mySerial(3, 2);        // SIM800L: RX, TX

int pirsensor = 10;
int buzzer = 12;
int redled = 13;
int greenled = 11;
int ledB = 9;
int ldr = A0;
int leitura;
volatile bool ldrState = false;

void ldrInterrupt();
void updateSerial();

void setup() {
  randomSeed(analogRead(0));
  Serial.begin(9600);
  mySerial.begin(9600);
  Serial.println("logging time completed!");
  pinMode(pirsensor, INPUT);
  pinMode(ldr, INPUT);
  pinMode(buzzer, OUTPUT);
  pinMode(redled, OUTPUT);
  pinMode(greenled, OUTPUT);
  pinMode(ledB, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(2), ldrInterrupt, RISING);
  digitalWrite(buzzer, LOW);
  digitalWrite(redled, LOW);
  digitalWrite(greenled, LOW);
  delay(100);
}

void loop() {
  if (digitalRead(pirsensor) == HIGH) {
    digitalWrite(buzzer, HIGH);
    digitalWrite(redled, HIGH);
    digitalWrite(greenled, LOW);
    Serial.println("making call");
    mySerial.println("AT");
    updateSerial();
    mySerial.print("ATD+ ");
    mySerial.print(ALERT_PHONE);
    mySerial.println(";");
    updateSerial();
    delay(3000);
    mySerial.println("ATH");
    updateSerial();
    delay(3000);
  }
  if (digitalRead(pirsensor) == LOW) {
    digitalWrite(buzzer, LOW);
    digitalWrite(redled, LOW);
    digitalWrite(greenled, HIGH);
    delay(3000);
  }
  if (ldrState) {
    digitalWrite(buzzer, LOW);
    digitalWrite(redled, LOW);
    digitalWrite(greenled, HIGH);
    delay(6000);
    ldrState = false;
  }

  // LDR with LED (night light)
  leitura = analogRead(ldr);
  Serial.println(leitura);
  if (leitura < 100) {
    digitalWrite(ledB, HIGH);
  } else {
    digitalWrite(ledB, LOW);
  }
}

void ldrInterrupt() {
  ldrState = true;
}

void updateSerial() {
  delay(500);
  while (Serial.available()) {
    mySerial.write(Serial.read());
  }
  while (mySerial.available()) {
    Serial.write(mySerial.read());
  }
}
