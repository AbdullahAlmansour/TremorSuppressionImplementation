#include <WiFi.h>
#include <WiFiUdp.h>
#include "config.h" // Include your Wi-Fi credentials and UDP port configuration

WiFiUDP udp;
// Buffer to hold exactly 2 bytes (one for each DAC channel)
uint8_t packetBuffer[2]; 

// Timeout time
unsigned long lastPacketTime = 0;

void setup() {
  Serial.begin(115200);
  
  // Connect to Wi-Fi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nConnected!");
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP()); // You will need this IP for the Python script
  
  // Start listening for UDP packets
  udp.begin(udpPort);

  lastPacketTime = millis(); // Initialize the last packet time
}

void loop() {
  // Check if a packet has been received
  int packetSize = udp.parsePacket();
  
  if (packetSize >= 2) {
    // Read the 2 bytes directly into the buffer
    udp.read(packetBuffer, 2);
    
    // Apply immediately to DAC pins 25 and 26
    dacWrite(25, packetBuffer[0]);
    dacWrite(26, packetBuffer[1]);
    lastPacketTime = millis(); // Update the last packet time
  }

  // In case of lost connection or no packets received for a while, set DAC outputs to 0
  // if (millis() - lastPacketTime > 500) {
  //   dacWrite(25, 0);
  //   dacWrite(26, 0);
  //   lastPacketTime = millis();
  // }
}