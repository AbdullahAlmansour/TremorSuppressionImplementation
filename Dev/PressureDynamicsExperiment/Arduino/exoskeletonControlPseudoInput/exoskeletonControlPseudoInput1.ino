
#include <ServoTimer2.h>

// Defining external control pins
#define pot1p A0
#define pot2p A1
#define pressureSensorp A2
#define angleSensorp A3
#define button1p 2
#define button2p 4
#define compressp 9
#define compressPulsep 3
#define servop 10

unsigned long tstart = 0;
unsigned long ti_prev = 0; // Previous time


// Pseudo-Random Input Parameters
const unsigned long Ti = 2000; // Input Switch Interval
uint8_t lfsr = 0xB8;  // Non-zero seed for input c : 8-bit LFSR PRBS
uint8_t lfsr_step(uint8_t lfsr) {
  // taps at bits 8, 6, 5, 4 for 8-bit LFSR (example)
  uint8_t bit = ((lfsr >> 7) ^ (lfsr >> 5) ^ (lfsr >> 4) ^ (lfsr >> 3)) & 1;
  return (lfsr << 1) | bit;
}
int i = 0; // counts


//// Acutators ///
// Servo Variables
ServoTimer2 valveServo;
const unsigned int valveoLow = 1000; // Open
const unsigned int valveHigh = 2000; // Closed
float uv = 0.0; // 0.0 - 1.0
// Compressor Variables
const unsigned int compressHigh = 800; // Full speed
const unsigned int compressLow = 0; // Off
float uc = 0.0; // 0.0 - 1.0


//// Sensing ////
// Pressure Variables
float pressureLevel = 0.0;


void setup() {

  // Setup Serial Communication
  Serial.begin(115200);
  // Setup pin modes
  // Push buttons
  pinMode(button1p, INPUT_PULLUP); 
  pinMode(button2p, INPUT_PULLUP); 
  // Servo
  valveServo.attach(servop); // Servo control pin
  // Compressor
  pinMode(compressp, OUTPUT); // Compressor control pin
  pinMode(compressPulsep, INPUT); // Compressor feedback pin

  // Setup PWM for compressor Control
  TCCR1A = 0;
  TCCR1B = 0;
  TCNT1 = 0;
  // Set to Fast PWM, 10-bit: WGM13:0 = 0b1110
  TCCR1A |= (1 << COM1A1);  // Non-inverted PWM on OC1A (Pin 9)
  TCCR1A |= (1 << WGM11);
  TCCR1B |= (1 << WGM13) | (1 << WGM12);
  TCCR1B |= (1 << CS10);    // No prescaler (timer clock = 16MHz)
  // Set TOP for 20kHz frequency
  ICR1 = 800;  // 16MHz / 20kHz = 800
  // Set initial duty cycle to 0%
  OCR1A = 0;

  valveServo.write(1000);
  // Wait until start button is pressed
  while(digitalRead(button1p)){}
  // Init Pressure sensing
  pressureLevel = 115.0*(1-analogRead(pressureSensorp)/1023.0);
  
  tstart = millis();
  ti_prev = tstart;

}

void loop() {
    
    // Pseudo-Random Input: Switch every Ti milliseconds
    if (millis() - ti_prev >= Ti) {
      i++;
      if (i > 255) {
        Serial.println("0,0,0"); 
        uc = 0.0;
        uv = 0.0;
        return;
      } // Terminate

      ti_prev = millis();

      lfsr = lfsr_step(lfsr);
      uint8_t bit = lfsr & 1;

      if (bit) {
        uc = 1.0;
        uv = 0.0;
      } else {
        uc = 0.0;
        uv = 1.0;
      }
    }
    valveServo.write(2000 - uv*1000);
    OCR1A = 800*uc;
    pressureLevel = 115.0*(1-analogRead(pressureSensorp)/1023.0);

    // Print Values on Serial Port
    Serial.print(millis() - tstart);
    Serial.print("\t");
    Serial.print(uc);
    Serial.print("\t");
    Serial.print(uv);
    Serial.print("\t");
    Serial.println(pressureLevel);
}


