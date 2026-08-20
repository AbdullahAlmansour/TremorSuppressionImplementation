
#include <ServoTimer2.h>

// Defining external control pins
const unsigned int pot1p = A0;
const unsigned int pot2p = A1;
const unsigned int pressureSensorp = A2;
const unsigned int angleSensorp = A3;
const unsigned int button1p = 2;
const unsigned int button2p = 4;
const unsigned int compressp = 9;
const unsigned int compressPulsep = 3;
const unsigned int servop = 10;

//// Acutators ///
// Servo Variables
ServoTimer2 valveServo;
const unsigned int valveoHigh = 1000; // 0
const unsigned int valveLow = 2000;
int valveVal = valveLow;
// Compressor Variables
const unsigned int compressHigh = 800;
const unsigned int compressLow = 0;
int compressVal = compressLow;
// Pseudo-Random Input Parameters
uint8_t lfsr1 = 0xB8;  // Non-zero seed for input c : 8-bit LFSR PRBS
uint8_t lfsr2 = 0xD3;  // Non-zero seed for input v : 8-bit LFSR PRBS
const unsigned long Ti = 18000; // Input Switch Interval
unsigned long ti_prev = 0; // Previous time
uint8_t lfsr_step(uint8_t lfsr) {
  // taps at bits 8, 6, 5, 4 for 8-bit LFSR (example)
  uint8_t bit = ((lfsr >> 7) ^ (lfsr >> 5) ^ (lfsr >> 4) ^ (lfsr >> 3)) & 1;
  return (lfsr << 1) | bit;
}


//// Sensing ////
// Sampling Periods and Timers
const unsigned long Tfast = 10.0;
unsigned long tf_prev = 0.0;
const unsigned long Tslow = 100.0;
unsigned long ts_prev = 0.0;
// Variables
// Pressure Variables
float pressureLevel = 0.0;
// Servo Angle
float angle = 0.0;
// Compressor Pulse Counter
float rpm = 0.0;
volatile unsigned int pulseCount = 0;
void ISR_pulse() {
  pulseCount++;  // Increment on each rising edge
}

// const int valveSteps[] = {2000, 1000}; // Close -> Open -> Close -> ...
const int valveSteps[] = {
  1000, 1000, 1052, 1000, 1105, 1000, 1157, 1000, 1210, 1000,
  1263, 1000, 1315, 1000, 1368, 1000, 1421, 1000, 1473, 1000,
  1526, 1000, 1578, 1000, 1631, 1000, 1684, 1000, 1736, 1000,
  1789, 1000, 1842, 1000, 1894, 1000, 1947, 1000, 2000, 1000
};

const int numValveSteps = sizeof(valveSteps) / sizeof(valveSteps[0]);
int valveIndex = 0;


const int compressSteps[] = {0, 800};

// const int compressSteps[] = {
//   800, 0, 757, 0, 715, 0, 673, 0, 631, 0,
//   589, 0, 547, 0, 505, 0, 463, 0, 421, 0,
//   378, 0, 336, 0, 294, 0, 252, 0, 210, 0,
//   168, 0, 126, 0, 84, 0, 42, 0, 0, 0
// }; // Turn on and off at different levels


const int numCompressSteps = sizeof(compressSteps) / sizeof(compressSteps[0]);
int compressIndex = 0;

int index = 0;

unsigned long startTime = 0;

void setup() {

  // Setup Serial Communication
  Serial.begin(115200);
  // Setup pin modes
  // Push buttons
  pinMode(button1p, INPUT_PULLUP); 
  pinMode(button2p, INPUT_PULLUP); 

  while(digitalRead(button1p)){} 

  // Servo
  valveServo.attach(servop); // Servo control pin
  // Compressor
  pinMode(compressp, OUTPUT); // Compressor control pin
  pinMode(compressPulsep, INPUT); // Compressor feedback pin
  attachInterrupt(digitalPinToInterrupt(compressPulsep), ISR_pulse, RISING); // Attach interrupt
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
  // Open valve
  valveServo.write(1000);
  // Wait 6 seconds
  delay(6000);
  // Then start

  // Reset all timers
  ti_prev = millis();
  tf_prev = ti_prev;
  ts_prev = tf_prev;
  startTime = ts_prev;

  // Init Pressure sensing
  pressureLevel = 115.0*(1-analogRead(pressureSensorp)/1023.0);
  
  // Wait until start button is pressed
  // Controlling only the valve angle, set compressval to high
  // compressVal = compressHigh/4;
  // valveVal = valveLow;
}

void loop() {
    
    // Pseudo-Random Input: Switch every Ti milliseconds
    if (millis() - ti_prev >= Ti) {
      ti_prev = millis();

      lfsr1 = lfsr_step(lfsr1);
      lfsr2 = lfsr_step(lfsr2);

      // Extract output bits (LSB)
      uint8_t c_bit = lfsr1 & 1;
      uint8_t v_bit = lfsr2 & 1;


      compressVal = compressSteps[compressIndex];
      // if (compressIndex == numCompressSteps - 1) Serial.println("0,0,0,0,0,0");
      compressIndex = (compressIndex + 1) % numCompressSteps;

      valveVal = valveSteps[valveIndex];
      if (valveIndex == numValveSteps - 1) Serial.println("0,0,0,0,0,0");
      valveIndex = (valveIndex + 1) % numValveSteps; // Wraps back to 0 after reaching the end
      
      //////// Controls Actuators ///////////
      valveServo.write(valveVal);
      OCR1A = compressVal;
    }

    
    //////// Sensing and Measurement ///////////
    // Faster sampling for high responsivity sensors
    if (millis() - tf_prev >= Tfast) {
      tf_prev = millis();
      pressureLevel = 115.0*(1-analogRead(pressureSensorp)/1023.0);
      angle = 100.0*(analogRead(angleSensorp)/1023.0); // 0 to 100%
    }

    // Slower sampling of motor speed
    unsigned long ts_diff = millis() - ts_prev;
    if (ts_diff >= Tslow) {
      ts_prev = millis();
      // Disable interrupts to safely read and reset the pulse count
      noInterrupts();
      unsigned int count = pulseCount;
      pulseCount = 0;
      interrupts();
      // Calculate RPM
      rpm = (count * 60.0) / (ts_diff / 1000.0);
    }

    // Print Values on Serial Port
    Serial.print(millis() - startTime);
    Serial.print("\t");
    Serial.print(compressVal/800.0);
    Serial.print("\t");
    Serial.print(2-valveVal/1000.0);
    Serial.print("\t");
    Serial.print(rpm);
    Serial.print("\t");
    Serial.print(angle);
    Serial.print("\t");
    Serial.println(pressureLevel);

}


