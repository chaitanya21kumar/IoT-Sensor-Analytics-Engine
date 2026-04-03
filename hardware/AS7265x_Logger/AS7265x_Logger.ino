/*
  AS7265x NIR Sensor Logger
  Reads spectral data from AS7265x sensor and sends via Serial
  Compatible with Python logging script
*/

#include <Wire.h>
#include "SparkFun_AS7265X.h"

AS7265X sensor;

void setup() {
  Serial.begin(9600);
  while (!Serial);  // Wait for serial port to connect

  Wire.begin();

  // Initialize the sensor
  if (!sensor.begin()) {
    Serial.println("ERROR: AS7265x not detected. Check wiring!");
    while (1);  // Halt
  }

  // Configure sensor
  sensor.disableIndicator();  // Turn off LED indicator
  sensor.setGain(3);          // 64x gain (0-3, where 3=64x)
  sensor.setMeasurementMode(3); // All LEDs on with all sensors
  sensor.setIntegrationCycles(49); // 50 * 2.8ms = 140ms integration time

  // Send header with all 18 channel names
  Serial.println("A,B,C,D,E,F,G,H,R,I,S,J,T,U,V,W,K,L");

  // Small delay to ensure header is sent
  delay(100);
}

void loop() {
  // Wait for command from Python script
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "READ") {
      // Take a reading
      sensor.takeMeasurements();

      // Read all 18 channels
      float readings[18];
      readings[0] = sensor.getCalibratedA();
      readings[1] = sensor.getCalibratedB();
      readings[2] = sensor.getCalibratedC();
      readings[3] = sensor.getCalibratedD();
      readings[4] = sensor.getCalibratedE();
      readings[5] = sensor.getCalibratedF();
      readings[6] = sensor.getCalibratedG();
      readings[7] = sensor.getCalibratedH();
      readings[8] = sensor.getCalibratedR();
      readings[9] = sensor.getCalibratedI();
      readings[10] = sensor.getCalibratedS();
      readings[11] = sensor.getCalibratedJ();
      readings[12] = sensor.getCalibratedT();
      readings[13] = sensor.getCalibratedU();
      readings[14] = sensor.getCalibratedV();
      readings[15] = sensor.getCalibratedW();
      readings[16] = sensor.getCalibratedK();
      readings[17] = sensor.getCalibratedL();

      // Send as CSV
      for (int i = 0; i < 18; i++) {
        Serial.print(readings[i], 2);  // 2 decimal places
        if (i < 17) {
          Serial.print(",");
        }
      }
      Serial.println();  // End of line
    }
  }
}
