#include <ADS1256.h>

#define PDWN_PIN_TP 8
#define CS_PIN_TP 9
#define DRDY_PIN_TP 10

#define PDWN_PIN_BM 5
#define CS_PIN_BM 6
#define DRDY_PIN_BM 7

#define SPI_MOSI MOSI
#define SPI_MISO MISO
#define SPI_SCK SCK
#define USE_SPI SPI

// ADS1256(const int8_t DRDY_pin, const int8_t RESET_pin, const int8_t SYNC_pin, const int8_t CS_pin, float VREF, SPIClass* spi = &SPI);
ADS1256 TOP(DRDY_PIN_TP, ADS1256::PIN_UNUSED, PDWN_PIN_TP, CS_PIN_TP, 2.500, &USE_SPI); // DRDY, RESET, PDWN/SYNC, CS, VRES, SPI
ADS1256 BOTTOM(DRDY_PIN_BM, ADS1256::PIN_UNUSED, PDWN_PIN_BM, CS_PIN_BM, 2.500, &USE_SPI); // DRDY, RESET, PDWN/SYNC, CS, VRES, SPI

int drateValues[16] = {
  DRATE_30000SPS,
  DRATE_15000SPS,
  DRATE_7500SPS,
  DRATE_3750SPS,
  DRATE_2000SPS,
  DRATE_1000SPS,
  DRATE_500SPS,
  DRATE_100SPS,
  DRATE_60SPS,
  DRATE_50SPS,
  DRATE_30SPS,
  DRATE_25SPS,
  DRATE_15SPS,
  DRATE_10SPS,
  DRATE_5SPS,
  DRATE_2SPS
};  //Array to store the sampling rates

void setup() {
  Serial.begin(115200);  //The value does not matter if you use an MCU with native USB
  while (!Serial) {}
  TOP.InitializeADC();  //See the documentation for every details
  BOTTOM.InitializeADC(); 
  delay(1000);
  //-------------------------------------------
  TOP.setPGA(PGA_1);  //0b00000000 - DEC: 0
  BOTTOM.setPGA(PGA_1);
  //--------------------------------------------
  //Set input channels
  TOP.setMUX(DIFF_6_7);  //0b01100111 - DEC: 103
  BOTTOM.setMUX(DIFF_6_7);
  //--------------------------------------------
  //Set DRATE
  TOP.setDRATE(DRATE_1000SPS);  //0b00010011 - DEC: 19
  BOTTOM.setDRATE(DRATE_1000SPS);
  //--------------------------------------------
  //Read back the above 3 values to check if the writing was succesful
  TOP.getPGA();
  BOTTOM.getPGA();
  delay(100);
  TOP.readRegister(MUX_REG);
  BOTTOM.readRegister(MUX_REG);
  delay(100);
  TOP.readRegister(DRATE_REG);
  BOTTOM.readRegister(DRATE_REG);
  delay(1000);
}


void loop() {
  float TOP_CHANNELS[8];  //Buffer that holds 8 conversions (8 single-ended channels)
  float BOTTOM_CHANNELS[8];
  for (int j = 0; j < 8; j++) {
    TOP_CHANNELS[j] = TOP.convertToVoltage(TOP.cycleSingle());  //store the converted single-ended results in the buffer
    BOTTOM_CHANNELS[j] = BOTTOM.convertToVoltage(BOTTOM.cycleSingle());
  }
  for (int i = 0; i < 16; i++) {
    if (i<8) {
      Serial.print(TOP_CHANNELS[i], 4);
      Serial.print(",");
    } else {
      Serial.print(BOTTOM_CHANNELS[i], 4);
      Serial.print(",");
    }
  }
  Serial.println();  //Printing a linebreak - this will put the next 8 conversions in a new line
}
