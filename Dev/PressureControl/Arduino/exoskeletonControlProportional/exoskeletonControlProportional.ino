
// Proportional Control for Soft Exoskeleton
/* This code implements a proportional control algorithm for pressure reference tracking in a soft exoskeleton.
 * The pressure is sensed by an NXP MPXV6115V gauge sensor and controlled by two inputs: a servo motor (based on M90S servo) that controls a 
 * ventilation valve and a pneumatic compressor (G4BL1273S).
*/

//// Libraries
#include <Wire.h>
#include <ServoTimer2.h>
#include <math.h>
#include <Adafruit_INA219.h> // For INA219 Current Sensor

//// Pinout
// Potentiometers
const int pot1p = A0;
const int pot2p = A1;
// Push buttons
const int button1p = 4;
const int button2p = 2;
// Sensors
const int pressureSensorp = A2;
// Servo Motor
const int servop = 10;
// Compressor
const int compressorp = 9;


//// Input Parameters and Variables
/// Servo Motor
ServoTimer2 valveServo;
// Pulse width for servo motor control: (2000-1000) : (0.0 - 1.0) : (fully closed - fully open) at f = 20kHz
const int fullyOpen_pulse_us = 1000; 
const int fullyClosed_pulse_us = 2000; 
float uv = 0.0; // Control signal for servo motor (0.0 - 1.0) where 0.0 is fully closed and 1.0 is fully open
/// Compressor
// Duty cycle for compressor control: (0-800) : (0.0 - 1.0) : (fully off - fully on) at f = 20kHz
const int fullyOn_duty = 800; 
const int fullyOff_duty = 0; 
float uc = 0.0; 


//// Dynamic Model Parameters
// Pressure Variables
float p = 0.0; // Measured Pressure
float pref = 0.0; // Desired Pressure Reference
float pref_dot = 0.0; // Derivative of Pressure Reference
float pinit = 0.0; // Initial Pressure (Offset at startup)
// Error Variables
float e = 0.0; // Tracking Error
// Proportional Controller
float u = 0.0;
float kp = 25.0;
float kpc = 0.413; // kpc50 was good
float kpv = 0.55; // kpv1.1 was good



// Tolerance Variables
const float tol = 0.01; // Tolerance for convergence

// Filter Variables
// Moving average
const int W = 5;                 // window size
float buffer[W] = {0};            // initialize buffer with zeros
int idx = 0;                      // current index
float p_sum = 0;                    // running sum
float p_moving_avg = 0;
// Another LPF
float alpha = 0.2;          // smoothing factor (0 < alpha < 1)
float pfilt = 0.0; // y[n-1] initially zero
// Timing Variables
unsigned long t = 0;
unsigned long t_init = 0;
unsigned long tprev= 0;
float tdiff = 0.0;


//// Reference Trajectory Parameters
float A = 20.0;              // Amplitude of the sinusoid
float T = 10.0;               // Period in seconds (adjust to your needs)
float f = 1.0 / T;           // Frequency in Hz


// Current Sensor Parameters
// Adafruit_INA219 ina219;
// float I = 0.0; // Current measurement

//// Functions
// compressor_setup: Configures Timer1 for Fast PWM mode to control the compressor
/* This function sets up Timer1 for Fast PWM mode with a frequency of 20kHz.
 * It initializes the timer, sets the mode to Fast PWM, and configures the output compare register for the compressor control.
*/
void compressor_init() {
  // Set Timer1 for Fast PWM mode
  TCCR1A = 0; // Clear Timer/Counter Control Register A
  TCCR1B = 0; // Clear Timer/Counter Control Register B
  TCNT1 = 0;  // Initialize counter value to 0

  // Set to Fast PWM, 10-bit: WGM13:0 = 0b1110
  TCCR1A |= (1 << COM1A1);  // Non-inverted PWM on OC1A (Pin 9)
  TCCR1A |= (1 << WGM11);
  TCCR1B |= (1 << WGM13) | (1 << WGM12);
  TCCR1B |= (1 << CS10);    // No prescaler (timer clock = 16MHz)

  // Set TOP for 20kHz frequency
  ICR1 = 800;  // 16MHz / 20kHz = 800

  // Set initial duty cycle to 0%
  OCR1A = fullyOff_duty;
}

// servo_setup: Configures the servo motor for valve control
/* This function initializes the servo motor by attaching it to the specified pin and setting its initial position.
 * The servo is set to the fully open position at startup.
*/
void servo_init() {
  // Attach the servo to the specified pin
  valveServo.attach(servop);
  // Set initial position of the servo
  valveServo.write(fullyOpen_pulse_us); // Start with valve fully open
}


// pressure_setup: Initializes the pressure sensor and reads the initial pressure
/* This function initializes the pressure sensor by reading the initial pressure for a short duration to average out noise.
 * It calculates the initial pressure offset (pinit) to be used in subsequent pressure measurements.
*/
void pressure_init() {

  // Initialize timers and pressure sensor
  tprev = millis();
  pinit = 0.0;
  int pinit_num = 0;
  
  // Read initial pressure for a short duration to average out noise
  while (millis() - tprev < 2000) {
    pinit_num += 1;
    pinit += 115.0 * (1.0 - analogRead(pressureSensorp) / 1023.0);
    delay(100);
  }
  pinit = pinit / pinit_num; // Average n readings

  // Initialize pressure filter
  pfilt = pinit; // Start with the initial pressure as the filtered value
}

// init_timers: Initializes timers for pressure sensor and control loop
/* This function initializes the timers used for the pressure sensor and control loop.
 * It sets the previous time and initial time to the current millis() value and resets the time difference.
*/
void init_timers() {
  // Initialize timers for pressure sensor and control loop
  tprev = millis();
  t_init = millis();
  t = 0;
  tdiff = 0.0;
}


// init_ina219: Initializes the INA219 current sensor
/* This function initializes the INA219 current sensor by checking if the sensor is connected and setting its calibration.
 * If the sensor is not found, it prints an error message and halts the program.
*/
// void init_ina219() {
//   // Initialize INA219 current sensor
//   if (!ina219.begin()) {
//     while (1);
//   }
//   ina219.setCalibration_32V_2A(); // Set calibration for 32V, 2A range
// } 

void pins_setup() {
  // Set pin modes for potentiometers
  pinMode(pot1p, INPUT);
  pinMode(pot2p, INPUT);
  // Set pin modes for push buttons
  pinMode(button1p, INPUT_PULLUP);
  pinMode(button2p, INPUT_PULLUP);
  // Set pin mode for pressure sensor
  pinMode(pressureSensorp, INPUT);
  // Set pin mode for servo motor control
  pinMode(servop, OUTPUT);
  // Set pin mode for compressor control
  pinMode(compressorp, OUTPUT);
}


// setup: Initializes the Arduino environment
void setup() {
  // Initialize Serial Communication
  Serial.begin(115200);
  // Setup pins
  pins_setup();
  // Setup Current Sensor
  // init_ina219();
  // Initialize compressor control
  compressor_init();
  // Initialize servo motor for valve control
  servo_init();
  // Initialize pressure sensor and read initial pressure
  pressure_init();
  // Wait for button press to start the control loop
  while(digitalRead(button1p)){}
  // Reset timers
  init_timers();
}

// Sinusoidal Reference: 40kPa with a frequency of f
void sinusoidal_ref(float f, unsigned long t, float &pref, float &pref_dot) {
  pref = 40.0 + 20.0 * sin(2 * PI * f * t / 1000.0);
  pref_dot = 20.0 * 2 * PI * f * cos(2 * PI * f * t / 1000.0) / 1000.0;
}

// Step Reference: 0 to 40kPa for the first 15 seconds, then back to 0kPa
void step_ref(unsigned long t, float &pref, float &pref_dot) {
  if (t < 10000) {
    pref = 0.0;    
  } else if (t < 20000) {
    pref = 40.0;   
  } else if (t < 30000) {
    pref = 20.0;   
  } else if (t < 40000) {
    pref = 40.0;   
  } else {
    pref = 0.0;
  }
  pref_dot = 0.0;
}

// Triangular Reference: 20kPa to 60kPa in 10 seconds, then back to 20kPa in the next 10 seconds
void triangular_ref(float f, unsigned long t, float &pref, float &pref_dot) {
  float period = 1000.0 / f; // One full triangle wave period in ms
  float t_mod = fmod((float)t, period); // Time within the current period
  float half_period = period / 2.0;

  if (t_mod < half_period) {
    // Ascending
    pref = 20.0 + 40.0 * (t_mod / half_period);
    pref_dot = 40.0 / half_period;
  } else {
    // Descending
    pref = 60.0 - 40.0 * ((t_mod - half_period) / half_period);
    pref_dot = -40.0 / half_period;
  }
}

// Sinusoidal Chirp Reference: Frequency increases linearly from 0.1Hz to 1Hz over 30 seconds
void sinusoidal_chirp_ref(float &f, float t, float &pref, float &pref_dot) {
  float f_min = 0.05;
  float f_max = 1.0;
  float T_chirp = 60.0;
  f = f_min + (t/T_chirp/1000.0) * (f_max - f_min);
  pref = 30.0 + 10.0 * sin(2 * PI * f * t / 1000.0);
  pref_dot = 20.0 * 2 * PI * f * cos(2 * PI * f * t / 1000.0) / 1000.0;
}



void loop() {
    ////////// Timers //////////////////
    t = millis() - t_init;
    tdiff = t - tprev;
    tprev = t;
    ////////// Reference Trajectory //////////
    // step_ref(t, pref, pref_dot);
    sinusoidal_ref(f, t, pref, pref_dot);
    // triangular_ref(f, t, pref, pref_dot);
    // sinusoidal_chirp_ref(f,t, pref, pref_dot);

    ////////// Measurements //////////
    // Measure pressure
    p = 115.0*(1.0-analogRead(pressureSensorp)/1023.0) - pinit;
    // Filter with Exponential Moving Average (LPF)
    pfilt = alpha * p + (1 - alpha) * pfilt;

    ////////// Error Calculation //////////
    e = (pref - p);
 
    ////////// Calculate Control Signal  //////////
    if (e > 0) {
      uc = kpc*e;
      uv = 0.0;
    } else {
      uv = -kpv*e;
      uc = 0.0;
    }
    
    ////////// Apply Control Signals //////////
    uc = constrain(uc, 0.0, 1.0);
    uv = constrain(uv, 0.0, 1.0);
    OCR1A = 800.0*uc; 
    valveServo.write(2000.0 - uv*1000.0);


    ////////// Current Measurement //////////
    // I = ina219.getCurrent_mA(); // Get current in mA from INA219

    ////////// Print through Serial  //////////
    Serial.print(t);
    Serial.print("\t");
    Serial.print(pref);
    Serial.print("\t");
    Serial.print(p);
    Serial.print("\t");
    Serial.print(uv);
    Serial.print("\t");
    Serial.print(uc);
    Serial.print("\t");
    int I = 0;
    Serial.print(I);
    Serial.print("\t");
    Serial.println(f);
    delay(2);

    ////////// Send Stop Signal (0,0,0,0,0,0) after 60 seconds //////////
    if (t > 30000) {
      OCR1A = fullyOff_duty; // Turn off compressor
      valveServo.write(fullyOpen_pulse_us); // Set servo to fully open
      Serial.println("0,0,0,0,0,0,0"); // Send stop
      while (1); // Stop the loop
    }
}
 

