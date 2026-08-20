
#include <ServoTimer2.h>
#include <HX711_ADC.h>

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
const int baseServop = 11;
const int baseServoPotp = A4; 
const int compressorp = 9;
// HX711 : Load-cell-based Force Sensor
// HX711 loadcell;
const int DATp = 6;
const int CLKp = 7;
HX711_ADC loadCell(DATp, CLKp);
// Communicating with Nano
const int startp = 5;

////// Defining constants and variables
// Exoskeleton Servo Motor 
ServoTimer2 valveServo;

// Experiment Base Servo Motor 
ServoTimer2 baseServo;  // Create servo object
// For point 1
// int baseServoAng = 1050.0;
// int baseStartAng = 1050.0;
// const int baseMinAngle = 1050.0; // This is near the bottom 
// const int baseMaxAngle = 1350.0; // This corresponds to max linear displacement
// For point 2
int baseServoAng = 1100.0;
int baseStartAng = 1100.0;
const int baseMinAngle = 1100.0;
const int baseMaxAngle = 1400.0;
const int baseMaxDispAng = baseMaxAngle - baseMinAngle; 
int expStep = 1;
int basePotAngle = 0;

unsigned long T_exp  = 60000; // was 60000 ms == 1 minute
bool debounced = 0;

// Compressor
float compressVal = 0;
float pulse = 0.0;

float pressureVals[] = {
  20.0, 30.0, 40.0, 50.0, 60.0, 70.0
};

float pressureLevel = 0.0;
float desiredLevel = 0.0;
const float minPressure = 10.0;
const float maxPressure = 70.0;
const int numPressureVals = sizeof(pressureVals) / sizeof(pressureVals[0]);;
int pressureIndex = 0;

// Loadcell
long Raw = 0;
float F = 0.0;
// Calibration constsants: F = a + b*Reading
float a = -26.59157f;        
float b = -0.00003429f;  

// PID Parameters
const float kp = 10.0; // Proportional gain
const float ki = 5.0; // Integral gain
const float alpha = 0.01; // Ratio of anti windup gain to integral gain
const float kaw = alpha*ki; // Anti windup gain
const float tol = 0.01; // Error tolerance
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

// Experimental setup-related Timers
unsigned long tprev_exp = 0;
unsigned long tdiff_exp = T_exp / baseMaxDispAng; 
// unsigned long tdiff_exp = 20;
unsigned long tmil = 0;
unsigned long t_ess = 0;
unsigned long T_ess = 3000;

unsigned long T_force = 100;

// State Machine
int state = 0;

void pinSetup(){
  pinMode(button1p, INPUT_PULLUP);
  pinMode(button2p, INPUT_PULLUP);
  pinMode(startp, OUTPUT);
  digitalWrite(startp, LOW);
  pinMode(compressorp, OUTPUT);
	// loadcell.begin(DATp, CLKp);
  loadCell.begin();
  loadCell.start(2000); // startup delay for tare
  loadCell.setCalFactor(1.0); // set your calibration factor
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
  valveServo.attach(exoServop);
  valveServo.write(1000);
  baseServo.attach(baseServop);
  baseServo.write(1000);
}


void setup() {
  // Start serial communication
  Serial.begin(115200);
  // Setup pins
  pinSetup();
  // Initialise compressor and servos
  compressorInit();
  servoInit();
  startTime = millis();
  tprev = startTime;
  tprev_exp = startTime;
  tmil = startTime;

  while(digitalRead(button1p)){}
  
}

void loop() {

  if (loadCell.update()) {
    Raw = loadCell.getData();
  }

  //////// State Machine ////////
  switch (state) {
      case 0: // Release pressure
          desiredLevel = minPressure;
          baseServoAng = baseMinAngle;
          OCR1A = 0.0; // Turn off compressor
          valveServo.write(1000); // Open the valve
          baseServo.write(baseServoAng);
          pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
          // increment if pressure reached minimum
          if (pressureLevel < 15.0) state++; 
          // if ((millis() - tprev_exp) > 5000) state++;
          break;

      case 1: // Increment to next pressure
          if (pressureIndex >= numPressureVals) pressureIndex = 0; // Repeating
          eAcc = 0.0; // reset integral
          desiredLevel = pressureVals[pressureIndex];
          pressureIndex++; // For next increment
          state++;
          tprev_exp = millis(); // reset steady state timer
          break;
      case 2:
          //////// Pressure Control ///////////
          pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
          e = (desiredLevel - pressureLevel)/115.0;
          tdiff = (millis() - tprev); // Time step
          tprev = millis();
          if (abs(e)<tol*desiredLevel/115.0) {
            valveServo.write(2000); // Close the valve
            OCR1A = 0.0; // Turn off compressor
            if ((millis() - tprev_exp) > T_ess){
              state++;
              tprev_exp = millis();
            }
          } else {
            //////// PID Control ///////////
            eAcc = eAcc + e*tdiff; // Integral Error
            u = kp*e + ki*eAcc;
            u_dash = constrain(u, 0.0, 1.0);
            u_aw = u_dash - u;
            eAcc = eAcc + u_aw*kaw*tdiff;

            if (u_dash > 0) {
              uc = 50.0 + 750.0*u_dash;
              valveServo.write(2000);
              OCR1A = uc;
            } else {
              uv = 1000.0 + u_dash*1000.0;
              OCR1A = 0;
              valveServo.write(uv);
            }
          }
          break;
      case 3: 
          // Small delay before applying force
          if ((millis() - tprev_exp) > 1000) {
            state++;
            tprev_exp = millis();
          }
          break;
      case 4:
          //////// Controller to Maintain Pressure ///////////
          pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
          e = (desiredLevel - pressureLevel)/115.0;
          tdiff = (millis() - tprev); // Time step
          tprev = millis();
          if (abs(e)<tol*desiredLevel/115.0) {
            valveServo.write(2000); // Close the valve
            OCR1A = 0.0; // Turn off compressor
          } else {
            //////// PID Control ///////////
            eAcc = eAcc + e*tdiff; // Integral Error
            u = kp*e + ki*eAcc;
            u_dash = constrain(u, 0.0, 1.0);
            u_aw = u_dash - u;
            eAcc = eAcc + u_aw*kaw*tdiff;

            if (u_dash > 0) {
              uc = 50.0 + 750.0*u_dash;
              valveServo.write(2000);
              OCR1A = uc;
            } else {
              uv = 1000.0 + u_dash*1000.0;
              OCR1A = 0;
              valveServo.write(uv);
            }
          }

          // Print Prssure and Force Values at constant rate
          tmil = millis();
          if ((tmil - tprev_exp) >= tdiff_exp) {
            //////// Print Level ///////////
            Serial.print(millis() - startTime); // Time since start
            Serial.print("\t");
            Serial.print(baseServoAng-baseStartAng); // Displacement
            // Serial.print(basePotAngle);
            Serial.print("\t");
            Serial.print(expStep); // Increasing or decreasing direction
            Serial.print("\t");
            Serial.print(desiredLevel); // Desired Pressure Level
            Serial.print("\t");
            Serial.print(pressureLevel); // Actual Pressure Level
            Serial.print("\t");
            Serial.println(Raw); // Raw Force Measurement

            // Increment Angle
            baseServoAng = baseServoAng + expStep;
            basePotAngle = analogRead(baseServoPotp);
            baseServo.write(baseServoAng);

            tprev_exp = tmil;
          }

          // Reverse direction when extremums are reached
          if (expStep == 1 && (baseServoAng >= (baseStartAng + baseMaxDispAng))) { // Max disp exceeded
            expStep = -1;
          } else if (expStep == -1 && (baseServoAng < baseStartAng)) { // Returned to start point
            expStep = 1;
            state++; // Go to next state
          }            
          break;

      case 5:
          // If next interation would exceed maximum pressure, reset
          if (pressureIndex+1 > numPressureVals) {
            pressureIndex = 0;
            Serial.print("0,0,0,0,0,0"); // To save the csv file (in accompanying python script)
          } else {
            state = 0;
          }
          // digitalWrite(startp, LOW);
          break;
        default:
          Serial.print("Unknown state: ");
          Serial.println(state);
          break;
  }
}


