#include <Arduino.h>
#include <SPI.h>

// Pin Definitions
#define PIN_CLKIN    25  // Master clock to ADS131M08 CLKIN
#define PIN_DIN      23  // MOSI
#define PIN_DOUT     19  // MISO
#define PIN_SCLK     18  // SCK
#define PIN_CS       5   // CS_N
#define PIN_SYNC_RST 4   // S/R_N (SYNC/RESET_N)
#define PIN_DRDY     26  // DRDY_N

// ADS131M08 requires SPI Mode 1 (CPOL = 0, CPHA = 1)
SPISettings adcSpiSettings(4000000, MSBFIRST, SPI_MODE1);

int32_t adcChannels[8];
uint16_t adcStatus = 0;

// Print every 20th sample (~195 Hz at 8 MHz CLKIN) so Serial Plotter stays smooth
const uint8_t DECIMATION_FACTOR = 20;
uint8_t sampleCounter = 0;

void setupClock() {
  // Generate 8 MHz clock on PIN_CLKIN (ESP32 Arduino Core 3.x)
  // For Arduino Core 2.x, use: ledcSetup(0, 8000000, 1); ledcAttachPin(PIN_CLKIN, 0); ledcWrite(0, 1);
  ledcAttach(PIN_CLKIN, 8000000, 1);
  ledcWrite(PIN_CLKIN, 1);
}

void resetADC() {
  digitalWrite(PIN_SYNC_RST, LOW);
  delay(5);
  digitalWrite(PIN_SYNC_RST, HIGH);
  delay(5);
}

int32_t parse24BitSigned(uint8_t b0, uint8_t b1, uint8_t b2) {
  int32_t value = ((int32_t)b0 << 16) | ((int32_t)b1 << 8) | (int32_t)b2;
  if (value & 0x00800000) {
    value |= 0xFF000000;
  }
  return value;
}

void readADCFrame() {
  uint8_t rxBuffer[30] = {0};

  SPI.beginTransaction(adcSpiSettings);
  digitalWrite(PIN_CS, LOW);

  for (int i = 0; i < 30; i++) {
    rxBuffer[i] = SPI.transfer(0x00);
  }

  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();

  adcStatus = ((uint16_t)rxBuffer[0] << 8) | rxBuffer[1];

  for (int ch = 0; ch < 8; ch++) {
    int offset = (ch + 1) * 3;
    adcChannels[ch] = parse24BitSigned(rxBuffer[offset], rxBuffer[offset + 1], rxBuffer[offset + 2]);
  }
}

void setup() {
  // High baud rate prevents serial buffer stalls
  Serial.begin(115200);
  while (!Serial);

  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);

  pinMode(PIN_SYNC_RST, OUTPUT);
  digitalWrite(PIN_SYNC_RST, HIGH);

  pinMode(PIN_DRDY, INPUT);

  setupClock();
  delay(10);

  SPI.begin(PIN_SCLK, PIN_DOUT, PIN_DIN, PIN_CS);
  resetADC();
}

void loop() {
  if (digitalRead(PIN_DRDY) == LOW) {
    readADCFrame();

    if (++sampleCounter >= DECIMATION_FACTOR) {
      sampleCounter = 0;

      // Format required by Arduino Serial Plotter: "CH0:val,CH1:val,...,CH7:val"
      for (int i = 0; i < 8; i++) {
        // Convert 24-bit signed raw count to millivolts (1.2V Vref, Gain = 1)
        float mV = (adcChannels[i] * 1200.0f) / 8388608.0f;
        Serial.printf("CH%d:%.3f", i, mV);
        if (i < 7) {
          Serial.print(",");
        }
      }
      Serial.println();
    }
  }
}