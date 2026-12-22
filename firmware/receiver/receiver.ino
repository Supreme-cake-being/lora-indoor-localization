#include <SPI.h>
#include <LoRa.h>
#include <math.h>

#define RECEIVER_ID 3                      // change to 1, 2 or 3 before uploading

const long FREQUENCY = 868100000;          // EU868

void setup() {
  Serial.begin(115200);
  if (!LoRa.begin(FREQUENCY)) {
    Serial.println(F("LoRa init failed"));
    while (true) {}
  }
  // These radio settings must match the transmitter
  LoRa.setSpreadingFactor(7);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.setSyncWord(0xF3);
  LoRa.enableCrc();
  Serial.println(F("rx_id,seq,rssi_dbm,snr_db,esp_dbm"));
}

void loop() {
  if (LoRa.parsePacket() == 0) return;

  char buf[24];
  byte n = 0;
  while (LoRa.available()) {
    char c = (char)LoRa.read();
    if (n < sizeof(buf) - 1) buf[n++] = c;
  }
  buf[n] = '\0';

  unsigned long seq;
  if (sscanf(buf, "T1,%lu", &seq) != 1) return;   // ignore other devices

  int rssi = LoRa.packetRssi();
  float snr = LoRa.packetSnr();
  float esp = rssi + snr - 10.0 * log10(1.0 + pow(10.0, snr / 10.0));

  Serial.print(RECEIVER_ID);  Serial.print(',');
  Serial.print(seq);          Serial.print(',');
  Serial.print(rssi);         Serial.print(',');
  Serial.print(snr, 2);       Serial.print(',');
  Serial.println(esp, 2);
}