#include "I2Cdev.h"
#include "MPU6050_6Axis_MotionApps20.h"
#include "Wire.h"

// Create MPU6050 object
MPU6050 mpu;

// DMP data
bool dmpReady = false;
uint8_t mpuIntStatus;   // holds actual interrupt status byte
uint8_t devStatus;      // return status after each device operation
uint16_t packetSize;    // expected DMP packet size
uint16_t fifoCount;     // count of all bytes currently in FIFO
uint8_t fifoBuffer[64]; // FIFO storage buffer

// Orientation data
Quaternion q;
VectorFloat gravity;
float ypr[3];

void setup() {
  Serial.begin(115200);
  Wire.begin();
  Wire.setClock(400000);  // 400kHz I2C speed

  Serial.println("Initializing MPU6050...");
  mpu.initialize();

  // Verify connection
  Serial.println(mpu.testConnection() ? "MPU6050 connection successful" : "MPU6050 connection failed");

  // Initialize DMP
  Serial.println("Initializing DMP...");
  devStatus = mpu.dmpInitialize();

  // You can optionally set offsets (calibration)
  mpu.setXAccelOffset(-17714);
  mpu.setYAccelOffset(-2787);
  mpu.setZAccelOffset(4961);
  mpu.setXGyroOffset(213);
  mpu.setYGyroOffset(-26);
  mpu.setZGyroOffset(51);

  if (devStatus == 0) {
    Serial.println("Enabling DMP...");
    mpu.setDMPEnabled(true);
    mpuIntStatus = mpu.getIntStatus();
    dmpReady = true;
    packetSize = mpu.dmpGetFIFOPacketSize();
    Serial.println("DMP ready!");
  } else {
    Serial.print("DMP init failed (code ");
    Serial.print(devStatus);
    Serial.println(")");
  }
}

void loop() {
  if (!dmpReady) return;

  fifoCount = mpu.getFIFOCount();
  if (fifoCount == 1024) {
    // FIFO overflow
    mpu.resetFIFO();
    Serial.println("FIFO overflow!");
    return;
  }

  if (fifoCount >= packetSize) {
    mpu.getFIFOBytes(fifoBuffer, packetSize);

    // Get quaternion + gravity + YPR
    mpu.dmpGetQuaternion(&q, fifoBuffer);
    mpu.dmpGetGravity(&gravity, &q);
    mpu.dmpGetYawPitchRoll(ypr, &q, &gravity);

    Serial.print("Yaw: ");
    Serial.print(ypr[0] * 180/M_PI);
    Serial.print("\tPitch: ");
    Serial.print(ypr[1] * 180/M_PI);
    Serial.print("\tRoll: ");
    Serial.println(ypr[2] * 180/M_PI);
  }
}
