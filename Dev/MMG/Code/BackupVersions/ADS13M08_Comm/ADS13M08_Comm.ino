#include <Arduino.h>
#include <SPI.h>
#include <ADS131M08.h>

// Pin Definitions (Adjust these to match your microcontroller routing)
#define ADS_CS_PIN    5   // Chip Select
#define ADS_DRDY_PIN  19   // Data Ready Input
#define ADS_RESET_PIN 2   // Hardware Reset (Optional but recommended)
#define CLKIN_PIN     25  // PWM Clock output pin (if generating clock from MCU)

// Instantiate the ADC object
ADS131M08 adc;

// Constants for voltage calculation (Assuming internal reference of 1.2V)
const float VREF = 1.2; 
const float LSB_SIZE = VREF / 8388607.0; // 2^23 - 1 for 24-bit signed data

void generateMCLK() {
    // Example for ESP32 to generate the required 8.192 MHz master clock on CLKIN_PIN
    #if defined(ESP32)
        // Use LEDC peripheral to generate a high-frequency clock
        ledcAttachChannel(CLKIN_PIN, 8192000, 1, 0); // 8.192 MHz, 1-bit resolution, channel 0
        ledcWrite(CLKIN_PIN, 1);                     // 50% duty cycle
    #endif
}

void setup() {
    Serial.begin(115200);
    while (!Serial);

    // 1. Initialise and start the Master Clock signal if needed
    generateMCLK();
    delay(50); // Allow clock to stabilise

    // 2. Hardware Reset the ADS131M08 if pin is connected
    pinMode(ADS_RESET_PIN, OUTPUT);
    digitalWrite(ADS_RESET_PIN, LOW);
    delayMicroseconds(5);
    digitalWrite(ADS_RESET_PIN, HIGH);
    delay(10); // Wait for power-up sequencing

    // 3. Initialise SPI bus
    SPI.begin();

    // 4. Initialise the ADS131M08 library
    Serial.println("Initialising ADS131M08...");
    adc.begin(ADS_CS_PIN, ADS_DRDY_PIN);

    // Optional: Configure Channel Gains if required by your application
    // Options: GAIN_1, GAIN_2, GAIN_4, GAIN_8, GAIN_16, GAIN_32, GAIN_64, GAIN_128
    // adc.setChannelGain(CH0, GAIN_1);
    
    Serial.println("ADC Ready. Accessing data channels...");
}

void loop() {
    // Check if the hardware Data Ready pin has gone LOW, indicating new samples are ready
    if (adc.isDataReady()) {
        
        // Print the channel data in a structured tabular format
        for (uint8_t i = 0; i < 8; i++) {
            // Read raw 24-bit signed integer (Two's Complement)
            int32_t raw_value = adc.readChannel(i);
            
            // Convert to actual voltage (accounts for signed 24-bit extension)
            float voltage = raw_value * LSB_SIZE;

            Serial.print("CH");
            Serial.print(i);
            Serial.print(": ");
            Serial.print(voltage, 6); // Print with high precision
            Serial.print(" V\t");
        }
        Serial.println();
    }
}