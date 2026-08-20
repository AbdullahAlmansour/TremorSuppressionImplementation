
#include <ServoTimer2.h>
#include "HX711.h"


////// Defining Pinout
// Potentiometers
const int pot1p = A0;
const int pot2p = A1;
// Push buttons
const int button1p = 4;
const int button2p = 2;
// Sensors
const int pressureSensorp = A2;
// Servo Motor and Compressor
const int exoServop = 10;
const int exoServoPotp = A3; 
const int compressorp = 9;
const unsigned int compressPulsep = 3;

////// Defining constants and variables
// Exoskeleton Servo Motor 
ServoTimer2 valveServo;
float valveVal = 0;
const int exoMinAngle = 1000; // Valve is fully open
const int exoMaxAngle = 2000; // Valve is fully closed
float angle = 0.0;

// Compressor
float compressVal = 0;
float pulse = 0.0;

// Pressure Sensor
float pressureVals[] = {40, 50, 60};
float pressureLevel = 0.0;
float desiredLevel = 0.0;
const float minPressure = 10.0;
const float maxPressure = 70.0;
const int numPressureVals = sizeof(pressureVals) / sizeof(pressureVals[0]);
int pressureIndex = 0;


// PID Parameters
const float kp = 10.0; // Proportional gain
const float ki = 5.0; // Integral gain
const float alpha = 0.01; // Ratio of anti windup gain to integral gain
const float kaw = alpha*ki; // Anti windup gain
const float tol = 0.02; // Error tolerance
float e = 0.0;
float eAcc = 0.0;
float u = 0.0;
float u_dash = 0.0;
float u_aw = 0.0; // Anti windup component
float uc = 0.0;
float uv = 0.0;

///// Timers
unsigned long startTime = 0;
unsigned long tprev= 0;
unsigned long tdiff = 0;
unsigned long tsm_prev = 0;
unsigned long Ti0 = 3000;
unsigned long Ti2 = 8000;
unsigned long Ti3 = 3000;
unsigned long Ti4 = 16000;

const unsigned long Tslow = 100.0;
unsigned long ts_prev = 0.0;

// unsigned long tdiff_exp = T_exp / baseMaxDispAng; // == 20 ms between increments
unsigned long tdiff_exp = 20;


// State Machine
int state = 0;


// const int valveSteps[] = {2000, 1000}; // Close -> Open -> Close -> ...
const int valveSteps[] = {
  1000, 1052, 1105, 1157, 1210, 1263, 1315, 1368, 1421, 1473,
  1526, 1578, 1631, 1684, 1736, 1789, 1842, 1894, 1947, 2000
};
const int numValveSteps = sizeof(valveSteps) / sizeof(valveSteps[0]);
int valveIndex = 0;

// const int compressSteps[] = {0, 800};
// const int compressSteps[] = {
//   800, 0, 757, 0, 715, 0, 673, 0, 631, 0,
//   589, 0, 547, 0, 505, 0, 463, 0, 421, 0,
//   378, 0, 336, 0, 294, 0, 252, 0, 210, 0,
//   168, 0, 126, 0, 84, 0, 42, 0, 0, 0
// }; // Turn on and off at different levels
// const int numCompressSteps = sizeof(compressSteps) / sizeof(compressSteps[0]);
// int compressIndex = 0;


float rpm = 0.0;
volatile unsigned int pulseCount = 0;
void ISR_pulse() {
  pulseCount++;  // Increment on each rising edge
}

void pinSetup(){
  pinMode(button1p, INPUT_PULLUP);
  pinMode(button2p, INPUT_PULLUP);
  pinMode(compressorp, OUTPUT);
  valveServo.attach(exoServop);
}

void compressorInit(){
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
}

void servoInit(){
  valveServo.write(1000);
}


void setup() {
  // Start serial communication
  Serial.begin(115200);
  // Setup pins
  pinSetup();
  // Initialise compressor and servos
  compressorInit();
  servoInit();


  attachInterrupt(digitalPinToInterrupt(compressPulsep), ISR_pulse, RISING); // Attach interrupt

  while(digitalRead(button1p)) {}

  // Wait to start
  startTime = millis();
  tprev = startTime;
  tsm_prev = startTime;
  ts_prev = startTime;
}


void loop() {

  //////// State Machine ////////
  pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
  switch (state) {
        case 0: // Release pressure
            if (millis() - tsm_prev >= Ti0) {
              tsm_prev = millis();
              state++;
            }
            uc = 0.0;
            uv = 1000;
            OCR1A = uc; // Turn off compressor
            valveServo.write(uv); // Open the valve
            break;
        case 1: // Increment to next pressure
            // desiredLevel = pressureVals[pressureIndex];
            desiredLevel = 75.0;
            eAcc = 0;
            tprev = millis();
            tsm_prev = millis();
            state++;
            break;
        case 2:
            //////// Pressure Control ///////////
            desiredLevel = 75.0;
            uc = 800;
            uv = 2000;
            OCR1A = uc;
            valveServo.write(uv);
            if (pressureLevel >= desiredLevel ) {
              uc = 0;
              uv = 2000;
              valveServo.write(uv); // Close the valve
              OCR1A = uc; // Turn off compressor
              state++;
            }
            


            // pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
            // e = (desiredLevel - pressureLevel)/115.0;
            // tdiff = (millis() - tprev); // Time step
            // tprev = millis();

            // if (abs(e)<tol*desiredLevel/115.0) {
            //   valveServo.write(2000); // Close the valve
            //   OCR1A = 0.0; // Turn off compressor
            //   if (millis() - tsm_prev >= Ti2) {
            //     tsm_prev = millis();
            //     state++;
            //   }
            // } else {
            //   //////// PID Control ///////////
            //   eAcc = eAcc + e*tdiff; // Integral Error
            //   u = kp*e + ki*eAcc;
            //   u_dash = constrain(u, -1.0, 1.0);
            //   u_aw = u_dash - u;
            //   eAcc = eAcc + u_aw*kaw*tdiff;
            //   if (u_dash > 0) {
            //     uc = 50.0 + 750.0*u_dash;
            //     uv = 2000;
            //     valveServo.write(uv);
            //     OCR1A = uc;
            //   } else {
            //     uv = 1000.0 - u_dash*1000.0;
            //     uc = 0;
            //     OCR1A = uc;
            //     valveServo.write(uv);
            //   }
            // }
              break;

        case 3: 
            if (millis() - tsm_prev >= Ti3) {
              tsm_prev = millis();
              // compressVal = compressSteps[compressIndex];
              // compressIndex = (compressIndex + 1) % numCompressSteps;
              valveVal = valveSteps[valveIndex];
              valveIndex = (valveIndex + 1) % numValveSteps;
              if (valveIndex == 0) {
                Serial.println("0,0,0,0,0,0");
              }
              
              state++;
              tsm_prev = millis();
            }
            break;

        case 4:
            eAcc = 0;
            uv = valveVal;
            valveServo.write(uv);
        
            if (millis() - tsm_prev >= Ti4) {
              tsm_prev = millis();
              valveVal = 1000;
              uv = valveVal;
              uc = 0;
              state = 0;
              tsm_prev = millis();
            }
            break;

         default:
            Serial.print("Unknown state: ");
            Serial.println(state);
            break;
    }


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

    //////// Print Level ///////////
    Serial.print(millis() - startTime);
    Serial.print("\t");
    Serial.print(OCR1A/800.0);
    Serial.print("\t");
    Serial.print(2-(uv/1000.0));
    Serial.print("\t");
    Serial.print(rpm);
    Serial.print("\t");
    Serial.print(state);
    Serial.print("\t");
    Serial.println(pressureLevel);

    delay(5);
}


