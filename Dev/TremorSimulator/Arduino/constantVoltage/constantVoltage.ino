#define ENC_A 2
#define ENC_B 3
#define PPR 200
#define ENA_motor 6

volatile long pulseCount = 0;
unsigned long prevMillis = 0;
float motorRPM = 0;
int f_des = 4;
int rpm_des = f_des * 60;
float motor_duty = 0;

float t_prev = 0.0;
float t_diff = 0.0;

float e = 0.0;
float e_acc = 0.0;
float kp = 0.0;
float ki = 1.0;

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENA_motor, OUTPUT);

  attachInterrupt(digitalPinToInterrupt(ENC_A), encoderISR, CHANGE);

  Serial.begin(115200);
  t_prev = millis();
}

void loop() {
  unsigned long t_now = millis();
  t_diff = t_now - t_prev;
  t_prev = t_now;

  // Update speed every 100ms
  if (t_now - prevMillis >= 100) {
    noInterrupts();
    long count = pulseCount;
    pulseCount = 0;
    interrupts();

    motorRPM = (count / (float)PPR) * 60.0 * (1000.0 / (t_now - prevMillis));
    prevMillis = t_now;

    Serial.println(motorRPM);
  }

  // PI control
  // e = rpm_des - motorRPM;
  // e_acc += e * (t_diff / 1000.0);
  // motor_duty = kp * e + ki * e_acc;
  motor_duty = 127;

  // Clamp duty
  if (motor_duty < 0) motor_duty = 0;
  if (motor_duty > 255) motor_duty = 255;

  analogWrite(ENA_motor, (int)motor_duty);
}

void encoderISR() {
  pulseCount++;
}