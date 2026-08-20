
// Model Predictive Control for Soft Exoskeleton
/* This code is accompanied by a Python script that implements a Model Predictive Control (MPC) algorithm for a soft exoskeleton.
 * The code is designed to interface with the python code, it measures the pneumatic pressure (by an NXP MPXV6115V) of the exoskelton 
 * and sends it to the python script via the serial port. The python uses casADi to solve the Nonlinear and Adaptive MPC problem, and 
 * send the control signal back to the Arduino as a byte (0-255). The control signal is then used to control the servo motor and compressor.
 * A positive control signal (0-127) is sent to the compressor, while a negative control signal (-128 to -1) is sent to the servo motor.
 * The pressure is sensed by an NXP MPXV6115V gauge sensor, and the control signals are sent to the servo motor and compressor.
 * The code also sends measurements from an IMU sensor (MPU 6050) via the serial port for tremor oscillation assessment. To be determined: use gyroscope, accelorometer or a compination of both. 
 * Alternatively: implement higher level loop here: determined desired pressure and send it to the MPC to calculate the optimal control input.
*/

//// Libraries
#include <ServoTimer2.h>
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

//// Defining parameters, objects and variables
/// Servo Motor
ServoTimer2 valveServo;
// Pulse width for servo motor control: 
// (2000-1000) : (0.0 - 1.0) : (fully closed - fully open) at f = 20kHz
const int fullyOpen_pulse_us = 1000; 
const int fullyClosed_pulse_us = 2000; 
float uv = 0.0; // Control signal for servo motor (0.0 - 1.0):(close - open) 

/// Compressor
// Duty cycle for compressor control:
// (0-800):(0.0 - 1.0):(close - open) at f = 20kHz
const int fullyOn_duty = 800; 
const int fullyOff_duty = 0; 
float uc = 0.0; 

/// Pressure Sensor
float p = 0.0; // Measured Pressure
float pinit = 0.0; // Initial Pressure (Offset at startup)
uint8_t p_out = (uint8_t)(0); // Convert to byte (0–255)

/// IMU 
MPU6050 mpu;
int16_t ax, ay, az, gx, gy, gz;

/// Timing Variables
unsigned long t = 0;
unsigned long t_init = 0;
unsigned long tprev= 0;
float tdiff = 0.0;


//// Functions declaration
void pins_setup();
void compressor_init();
void servo_init();
void pressure_init();
void mpu_setup();
void init_timers();

// setup: Initializes the Arduino environment
void setup() {
  // Initialize Serial Communication
  Serial.begin(115200);
  // Setup pins
  pins_setup();
  // Setup Current Sensor
  mpu_setup();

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
  // uint16_t gy_int = (uint16_t)(gy * 10);
  // uint8_t gy_low = gy_int & 0xFF;
  // uint8_t gy_high = (gy_int >> 8) & 0xFF;
  // int16_t ay_int = ay;
  // uint8_t ay_low  = ay_int & 0xFF;
  // uint8_t ay_high = (ay_int >> 8) & 0xFF;
  //// Gyroscope
    // Around x
    int16_t gx_int = gx;
    uint8_t gx_low  = gx_int & 0xFF;
    uint8_t gx_high = (gx_int >> 8) & 0xFF;
    // Around y
    int16_t gy_int = gy;
    uint8_t gy_low  = gy_int & 0xFF;
    uint8_t gy_high = (gy_int >> 8) & 0xFF;
    // Around z
    int16_t gz_int = gz;
    uint8_t gz_low  = gz_int & 0xFF;
    uint8_t gz_high = (gz_int >> 8) & 0xFF;

    //// Accelerometer
    // Around x
    int16_t ax_int = ax;
    uint8_t ax_low  = ax_int & 0xFF;
    uint8_t ax_high = (ax_int >> 8) & 0xFF;
    // Around y
    int16_t ay_int = ay;
    uint8_t ay_low  = ay_int & 0xFF;
    uint8_t ay_high = (ay_int >> 8) & 0xFF;
    // Around z
    int16_t az_int = az;
    uint8_t az_low  = az_int & 0xFF;
    uint8_t az_high = (az_int >> 8) & 0xFF;

  // Serial.write(p_out);    // Send back pressure as byte
  // Serial.write(gy_low);
  // Serial.write(gy_high);
  // Serial.write(ay_low);
  // Serial.write(ay_high);
  Serial.write(p_out);    // 1 byte
  Serial.write(gx_low);
  Serial.write(gx_high);
  Serial.write(gy_low);
  Serial.write(gy_high);
  Serial.write(gz_low);
  Serial.write(gz_high);
  Serial.write(ax_low);
  Serial.write(ax_high);
  Serial.write(ay_low);
  Serial.write(ay_high);
  Serial.write(az_low);
  Serial.write(az_high);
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

    //// Gyroscope
    // Around x
    int16_t gx_int = gx;
    uint8_t gx_low  = gx_int & 0xFF;
    uint8_t gx_high = (gx_int >> 8) & 0xFF;
    // Around y
    int16_t gy_int = gy;
    uint8_t gy_low  = gy_int & 0xFF;
    uint8_t gy_high = (gy_int >> 8) & 0xFF;
    // Around z
    int16_t gz_int = gz;
    uint8_t gz_low  = gz_int & 0xFF;
    uint8_t gz_high = (gz_int >> 8) & 0xFF;

    //// Accelerometer
    // Around x
    int16_t ax_int = ax;
    uint8_t ax_low  = ax_int & 0xFF;
    uint8_t ax_high = (ax_int >> 8) & 0xFF;
    // Around y
    int16_t ay_int = ay;
    uint8_t ay_low  = ay_int & 0xFF;
    uint8_t ay_high = (ay_int >> 8) & 0xFF;
    // Around z
    int16_t az_int = az;
    uint8_t az_low  = az_int & 0xFF;
    uint8_t az_high = (az_int >> 8) & 0xFF;
    


    Serial.write(p_out);    // 1 byte
    Serial.write(gx_low);
    Serial.write(gx_high);
    Serial.write(gy_low);
    Serial.write(gy_high);
    Serial.write(gz_low);
    Serial.write(gz_high);
    Serial.write(ax_low);
    Serial.write(ax_high);
    Serial.write(ay_low);
    Serial.write(ay_high);
    Serial.write(az_low);
    Serial.write(az_high);
  }
}

//// Defining Functions
// pins_setups: Configure the pin modes according to the prototyping pneumatic control circuit board.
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
}

// mpu_setup: Change the sensitivity of the MPU
void mpu_setup() {
  // init_ina219();
  mpu.initialize();
  if (!mpu.testConnection()) {
    while (1);
  }
  // Set accelerometer to ±16g (lowest sensitivity)
  mpu.setFullScaleAccelRange(MPU6050_ACCEL_FS_16);
  // Set gyroscope to ±2000°/s (lowest sensitivity)
  mpu.setFullScaleGyroRange(MPU6050_GYRO_FS_2000);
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


