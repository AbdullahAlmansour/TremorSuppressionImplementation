
// Model Predictive Control for Soft Exoskeleton
/* This code is accompanied by a Python script that implements a Model Predictive Control (MPC) algorithm for a soft exoskeleton.
 * The code is designed to interface with the python code, it measures the pneumatic pressure (by an NXP MPXV6115V) of the exoskelton 
 * and sends it to the python script via the serial port. The python uses casADi to solve the Nonlinear and Adaptive MPC problem, and 
 * send the control signal back to the Arduino as a byte (0-255). The control signal is then used to control the servo motor and compressor.
 * A positive control signal (0-127) is sent to the compressor, while a negative control signal (-128 to -1) is sent to the servo motor.
 * The pressure is sensed by an NXP MPXV6115V gauge sensor, and the control signals are sent to the servo motor and compressor.
 * The code also send teh gyroscope angular measurements from MPU 6050 via the serial port for tremor oscillation assessment.
*/

//// Libraries
#include <ServoTimer2.h>
// #include <Adafruit_INA219.h> // For INA219 Current Sensor
#include <MPU6050.h>
#include <Wire.h>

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
uint8_t p_out = (uint8_t)(0); // Convert to byte (0–255)
// Error Variables
float e = 0.0; // Tracking Error
// Proportional Controller
float u = 0.0;
float kp = 25.0;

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


// IMU 
MPU6050 mpu;
int16_t ax, ay, az, gx, gy, gz;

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
    pinit += 1.0 - analogRead(pressureSensorp) / 1023.0;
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
  mpu.initialize();
  if (!mpu.testConnection()) {
    while (1);
  }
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
  // Measure initial current
  // I = ina219.getCurrent_mA(); // Get current in mA from INA219
  mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
  uint16_t gx_int = (uint16_t)(gx * 10); // Scale to deci-mA 
  uint16_t gy_int = (uint16_t)(gy * 10);
  uint16_t gz_int = (uint16_t)(gz * 10); 
  uint8_t gx_low = gx_int & 0xFF;
  uint8_t gx_high = (gx_int >> 8) & 0xFF;
  uint8_t gy_low = gy_int & 0xFF;
  uint8_t gy_high = (gy_int >> 8) & 0xFF;
  uint8_t gz_low = gz_int & 0xFF;
  uint8_t gz_high = (gz_int >> 8) & 0xFF;

  Serial.write(p_out);    // Send back pressure as byte
  Serial.write(gx_low);
  Serial.write(gx_high);
  Serial.write(gy_low);
  Serial.write(gy_high);
  Serial.write(gz_low);
  Serial.write(gz_high);
 
}

void loop() {
   if (Serial.available()) {
    // Discard all but the last byte (latest command)
    while (Serial.available() > 1) {
      Serial.read();
    }

    uint8_t u_byte = Serial.read();  // Read control byte from Python (0–255)
    float u = (u_byte / 127.5) - 1.0;  // Convert to range [-1.0, 1.0]

    // Split into positive and negative components
    float uc = max(0.0, u);   // Compressor
    float uv = max(0.0, -u);  // Valve

    // Apply compressor and valve control
    OCR1A = (int)(800.0 * uc);  // PWM control for compressor (0–800)
    valveServo.write(2000.0 - 1000.0 * uv);  // Servo pulse for valve (2000–1000 μs)

    // Read pressure sensor and map to byte (0–255)
    p = 1.0 - analogRead(pressureSensorp) / 1023.0; // Normalize and offset
    p_out = (uint8_t)(p * 255.0);       // Convert to byte (0–255)

    // Measure current
    // I = ina219.getCurrent_mA(); // Get current in mA from INA
    mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
    int16_t gx_int = gx;  // keep signed
    int16_t gy_int = gy;
    int16_t gz_int = gz;

    uint8_t gx_low  = gx_int & 0xFF;
    uint8_t gx_high = (gx_int >> 8) & 0xFF;

    uint8_t gy_low  = gy_int & 0xFF;
    uint8_t gy_high = (gy_int >> 8) & 0xFF;

    uint8_t gz_low  = gz_int & 0xFF;
    uint8_t gz_high = (gz_int >> 8) & 0xFF;

    Serial.write(p_out);    // 1 byte
    Serial.write(gx_low);   // 2 bytes
    Serial.write(gx_high);
    Serial.write(gy_low);
    Serial.write(gy_high);
    Serial.write(gz_low);
    Serial.write(gz_high);
  }
}


