// Libraries
#include <ADS1256.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include "network_config.h"

// ADS1256 SPI Communication Pins
#define PDWN_PIN 16
#define CS_PIN 5
#define DRDY_PIN 17
#define SPI_MOSI MOSI
#define SPI_MISO MISO
#define SPI_SCK SCK
#define USE_SPI SPI
// ADS1256 object
ADS1256 ADC(DRDY_PIN, ADS1256::PIN_UNUSED, PDWN_PIN, CS_PIN, 2.500, &USE_SPI);

// Network configuration
const char* ssid     = NETWORK_SSID;
const char* password = NETWORK_PASS;
const char* hostIP   = HOST_IP;
const int udpPort    = UDP_PORT;

// Strict 19-byte packed structure (Matches Python "=BB8HB")
struct __attribute__((__packed__)) SensorPacket {
  uint8_t startMarker[2]; 
  uint16_t sensors[8];   // 8 channels * 2 bytes = 16 bytes
  uint8_t checksum;       
};

SensorPacket packet;
WiFiUDP udp;
unsigned long lastSampleTime = 0;

void setup() {
  Serial.begin(1500000);  
  
  // Connect to Wi-Fi network
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(100);
  }

  packet.startMarker[0] = 0xAA;
  packet.startMarker[1] = 0xBB;

  ADC.InitializeADC();  
  delay(500);
  
  ADC.setPGA(PGA_1);  
  delay(100);
  
  // Set high data rate so the MUX can cycle 8 channels within 1ms
  ADC.setDRATE(DRATE_15000SPS);  
  delay(100);

  lastSampleTime = micros();
}

void loop() {
  unsigned long currentTime = micros();
  
  // Enforce strict 1kHz sampling rate loop
  if (currentTime - lastSampleTime >= 1000) {
    lastSampleTime = currentTime;
    
    uint8_t calcChecksum = 0;
    for (int i = 0; i < 8; i++) {
      float voltage = ADC.convertToVoltage(ADC.cycleSingle()); 
      packet.sensors[i] = (uint16_t)(voltage * 10000.0f); 
      // Compute checksum across the 2 bytes of this channel
      calcChecksum ^= (packet.sensors[i] & 0xFF);
      calcChecksum ^= ((packet.sensors[i] >> 8) & 0xFF);
    }
    packet.checksum = calcChecksum;
    
    //Stream packet over UDP
    udp.beginPacket(hostIP, udpPort);
    udp.write((uint8_t*)&packet, sizeof(packet));
    udp.endPacket();
  }
}