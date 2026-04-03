#include <Wire.h>
#include "SparkFun_AS7265X.h"

AS7265X sensor;

void setup() {
  Serial.begin(9600);
  Wire.begin();

  if (!sensor.begin()) {
    Serial.println("AS7265x not detected. Check wiring.");
    while (1);
  }

  Serial.println("AS7265x connected!");
  sensor.disableIndicator();   // Optional
  sensor.setGain(64);          // Gain: 1, 3.7, 16, 64
  sensor.setIntegrationCycles(50); // ms
}

void loop() {
  sensor.enableBulb(AS7265x_LED_WHITE);
  sensor.enableBulb(AS7265x_LED_IR);
  sensor.enableBulb(AS7265x_LED_UV);

  sensor.takeMeasurements();

  sensor.disableBulb(AS7265x_LED_WHITE);
  sensor.disableBulb(AS7265x_LED_IR);
  sensor.disableBulb(AS7265x_LED_UV);

  Serial.println("Spectral Data:");

  Serial.print("A: "); Serial.println(sensor.getCalibratedA());
  Serial.print("B: "); Serial.println(sensor.getCalibratedB());
  Serial.print("C: "); Serial.println(sensor.getCalibratedC());
  Serial.print("D: "); Serial.println(sensor.getCalibratedD());
  Serial.print("E: "); Serial.println(sensor.getCalibratedE());
  Serial.print("F: "); Serial.println(sensor.getCalibratedF());
  Serial.print("G: "); Serial.println(sensor.getCalibratedG());
  Serial.print("H: "); Serial.println(sensor.getCalibratedH());
  Serial.print("R: "); Serial.println(sensor.getCalibratedR());
  Serial.print("I: "); Serial.println(sensor.getCalibratedI());
  Serial.print("S: "); Serial.println(sensor.getCalibratedS());
  Serial.print("J: "); Serial.println(sensor.getCalibratedJ());
  Serial.print("T: "); Serial.println(sensor.getCalibratedT());
  Serial.print("U: "); Serial.println(sensor.getCalibratedU());
  Serial.print("V: "); Serial.println(sensor.getCalibratedV());
  Serial.print("W: "); Serial.println(sensor.getCalibratedW());
  Serial.print("K: "); Serial.println(sensor.getCalibratedK());
  Serial.print("L: "); Serial.println(sensor.getCalibratedL());

  Serial.println("---------------------");
  delay(2000);
}
