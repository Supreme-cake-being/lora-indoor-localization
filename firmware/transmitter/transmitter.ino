#include <SPI.h>
#include <LoRa.h>

const long FREQUENCY = 868100000;          // EU868
const unsigned long INTERVAL_MS = 5000;    // keeps duty cycle below 1% at SF7
const int TX_POWER = 14;                   // dBm, keep fixed for all measurements

unsigned long seq = 0;

void setup() {
  Serial.begin(115200);
  if (!LoRa.begin(FREQUENCY)) {
    Serial.println(F("LoRa init failed"));
    while (true) {}
  }
  // These radio settings must match the receivers
  LoRa.setSpreadingFactor(7);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.setSyncWord(0xF3);
  LoRa.enableCrc();
  LoRa.setTxPower(TX_POWER);
  Serial.println(F("Transmitter ready"));
}

void loop() {
  LoRa.beginPacket();
  LoRa.print(F("T1,"));
  LoRa.print(seq);
  LoRa.endPacket();

  Serial.print(F("Sent "));
  Serial.println(seq);
  seq++;
  delay(INTERVAL_MS);
}