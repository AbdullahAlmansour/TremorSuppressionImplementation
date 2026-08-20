////////// Sync Time over WiFi with NTP Server //////////
#include <time.h>
#include <esp_timer.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include "wifi_cred.h" 

// Remote IP and port: 
const char* remoteIP = "172.20.10.3"; // IP address of the receiving computer
const int remotePort = 12345;
WiFiUDP udp; // Create a UDP instance
// NTP Server
const char* ntpServer = "pool.ntp.org";
const long gmtOffset_sec = 0; // Adjust as needed for your timezone
const int daylightOffset_sec = 0; // Adjust as needed for daylight saving time

void syncTimeOverWifi() {
  // Connect to WiFi with ssid and pass from wifi.h
  WiFi.begin(ssid, pass);
  // Feedback to user via Serial Monitor
  // Serial.print("Connecting to WiFi");
  // Wait until connected to WiFi
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    // Serial.print(".");
  }
  udp.begin(remotePort);
  // Sync time with NTP server
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);
  // Wait for successful time sync
  struct tm timeinfo;
  while (!getLocalTime(&timeinfo)) {
    // Serial.println("Waiting for NTP sync...");
    delay(500);
  }
  // Serial.println("Time synchronized with NTP server");
  // Disconnect WiFi : no longer needed
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
}

/////////// Loadcell ///////////
#include <HX711_ADC.h> 
const int DATp = 22; // HX711 Data pin (DOUT)
const int CLKp = 23; // HX711 Clock pin (SCK)
HX711_ADC loadCell(DATp, CLKp);
long force_Raw = 0;

void loadcellInit(){
  unsigned long stabilizingtime = 2000;
  boolean _tare = true;
  loadCell.begin();
  loadCell.start(stabilizingtime, _tare);
  if (loadCell.getTareTimeoutFlag() || loadCell.getSignalTimeoutFlag()) {
    Serial.println("Timeout, check MCU>HX711 wiring and pin designations");
    while (1);
  } else {
    loadCell.setCalFactor(23.62); 
    Serial.println("Startup is complete");
  }
  while (!loadCell.update());
}

///////// Potentiometer ////////////
const int Potp = 36; // GPIO pin 36 :: Vp
const float angle_range = 106.6; // Full range from 0 to 4095 ADC reading 
const float mid_reading = 0.43; // In the normalised range [0 to 1]
const float mid_angle = 90.0; // Center the angles around this angle

////////// Sensor Packet Structure ////////////
struct __attribute__((packed)) SensorPacket {
    uint8_t startByte = 0xAA; // Start marker to help Python find the packet
    int64_t tv_sec;
    int32_t tv_usec;
    float force;              // 4 bytes
    float angle;              // 4 bytes
};
SensorPacket packet;

///////// Main Start ////////////
void setup() {
  Serial.begin(115200);
  syncTimeOverWifi();
  loadcellInit();
}


void loop() {
  if (loadCell.update()) {
    struct timeval tv;  
    gettimeofday(&tv, NULL); // Gets system time from internal RTC

    SensorPacket packet;
    packet.tv_sec = tv.tv_sec;
    packet.tv_usec = tv.tv_usec;

    float force = loadCell.getData(); 
    packet.force = force; // Force in Newtons
    
    float angle = angle_range * ((analogRead(Potp)/4095.0) - mid_reading) + mid_angle;
    packet.angle = angle; // Angle in degrees
    
    Serial.write((uint8_t*)&packet, sizeof(packet));
  }
}
///////// Main End ////////////



