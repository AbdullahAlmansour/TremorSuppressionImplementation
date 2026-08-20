#include <Arduino.h>
#include <SPI.h>
#include "ADS131M08.h"

// Define the SPI and control pins for the ADS131M08
// (Adjust these pin numbers to match your specific hardware layout/MCU)
#define ADC_CLK_PIN    18
#define ADC_MISO_PIN   19
#define ADC_MOSI_PIN   23
#define ADC_CS_PIN     5
#define ADC_DRDY_PIN   4
#define ADC_RESET_PIN  2
#define ADC_EN 22

// Instantiate the ADC object
ADS131M08 adc;
#define ADC_MASTER_CLK_PIN  21

void setup() {
  // Initialise serial communication for debugging
  Serial.begin(115200);
  while (!Serial) {
    delay(10); // Wait for serial port to connect
  }
  Serial.println("Initialising ADS131M08 ADC...");

  // Channel 0, 8.192 MHz frequency, 1-bit resolution (50% duty cycle)
  // ledcSetup(0, 8192000, 1);
  // ledcAttachPin(ADC_MASTER_CLK_PIN, 0);
  // ledcWrite(0, 1); // Turn on the clock output

  // --- New ESP32 Core v3.x LEDC API Syntax ---
  // Configures the pin, frequency, and resolution all in one call:
  // ledcAttach(pin, frequency_hz, resolution_bits);
  ledcAttach(ADC_MASTER_CLK_PIN, 8192000, 3);
  // Sets the duty cycle directly on the target pin.
  // With a 3-bit resolution (values 0-7), a value of 4 delivers a clean 50% square wave.
  ledcWrite(ADC_MASTER_CLK_PIN, 4);

  digitalWrite(ADC_EN, HIGH);
  // 1. Start the ADC with the designated pin configuration
  adc.begin(ADC_CLK_PIN, ADC_MISO_PIN, ADC_MOSI_PIN, ADC_CS_PIN, ADC_DRDY_PIN, ADC_RESET_PIN);
  


  // 2. Perform a hardware reset to ensure a clean state
  Serial.println("Resetting ADC...");
  adc.reset();
  delay(20); // Allow time for the device to wake up

  // 3. Verify communication by reading the Device ID
  uint16_t deviceId = adc.getId();
  Serial.print("Device ID Registry Value: 0x");
  Serial.println(deviceId, HEX);

  // 4. Configure global ADC settings
  // Set power mode: 0 = Very-low-power, 1 = Low-power, 2 = High-resolution, 3 = High-performance
  adc.setPowerMode(3); 
  
  // Set Over-Sampling Ratio (OSR): e.g., 0 = OSR 128, 1 = OSR 256, 5 = OSR 4096, etc.
  adc.setOsr(5); 

  // 5. Configure individual channels (Enabling and setting PGA gains)
  for (uint8_t i = 0; i < 8; i++) {
    // Enable the channel
    adc.setChannelEnable(i, 1);
    
    // Set Programmable Gain Amplifier (PGA) to 1x
    adc.setChannelPGA(i, ADS131M08_PgaGain::PGA_1);
    
    // Define full-scale voltage range for scaling calculations (typically 1.2V internal ref)
    adc.setFullScale(i, 1.2); 
    
    // Optional: Select input mux connection (0 = Normal analog input)
    adc.setInputChannelSelection(i, 0);
  }

  Serial.println("ADC Configuration complete. Awaiting data...");
}

void loop() {
  // Check if the hardware DRDY pin has transitioned LOW, signaling new data is available
  if (adc.isDataReady()) {
    
    // Read raw data and scale it to floating-point voltage values automatically
    AdcOutput outputData = adc.readAdcFloat();
    
    // Print the status word and the converted voltage for all 8 channels
    // Serial.print("Status: 0x");
    // Serial.print(outputData.status, HEX);
    // Serial.print(" | Volts: ");
    // for (uint8_t i = 0; i < 8; i++) {
    //   Serial.print("Ch");
    //   Serial.print(i);
    //   Serial.print(": ");
    //   // Print float value with 6 decimal places for high precision
    //   Serial.print(outputData.ch[i].f, 6); 
      
    //   if (i < 7) {
    //     Serial.print(", ");
    //   }
    // }

    for (uint8_t i = 0; i < 8; i++) {
      // Print float value with 6 decimal places for high precision
      Serial.print(outputData.ch[i].f, 6); 
      if (i < 7) {
        Serial.print(",");
      }
    }
    Serial.println();
  }
}
