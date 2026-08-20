
#include <SoftwareSerial.h>
SoftwareSerial nanoSerial(7, 6); // RX = 7, TX = 6

#include <ServoTimer2.h>

// Defining external control pins
#define pot1p A0
#define pot2p A1
#define pressureSensorp A2
#define button1p 2
#define button2p 4
#define servop 10
#define minAngle 1000 // 0
#define maxAngle 2000 // 180

#define compressorp 9

ServoTimer2 valveServo;
float valveVal = 0;
float compressVal = 0;

float pressureLevel = 0.0;
float desiredLevel = 0.0;
float desiredLevel_init = 25;


float eAcc = 0.0;
float e = 0.0;
float kp = 1.0;
float ki = 0.1;
float kpc = 1.0;
float kic = 0.1;
float kpv = 1.0;
float kiv = 0.1;


unsigned long tprev= 0.0;
float tdiff = 0.0;
float tol = 0.02;

float u = 0.0;
float u_dash = 0.0;
float u_aw = 0.0; // Anti windup component
float uc = 0.0;
float uv = 0.0;

float alpha = 0.01; // Ratio of anti windup gain to integral gain
float kaw = alpha*ki; // Anti windup component

bool repeat = 0;

// Printing
unsigned long tprint = 0;
unsigned long tprint_prev = 0;
unsigned long tprint_interval = 100;

void setup() {
  Serial.begin(115200);
  // nanoSerial.begin(115200);
  pinMode(button1p, INPUT_PULLUP);
  pinMode(button2p, INPUT_PULLUP);
  pinMode(compressorp, OUTPUT);
  valveServo.attach(10);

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
  // while(digitalRead(button1p)){}
  
  desiredLevel = desiredLevel_init;
  

  while(digitalRead(button2p)){}


  tprev = millis();
}

void loop() {


    if (!digitalRead(button1p)) {
      valveServo.write(1000); // Close the valve
      OCR1A = 0.0; // Turn off compressor
      desiredLevel += 10.0;
      repeat = 1;
      while (!digitalRead(button1p)) {
        pressureLevel = 115.0*(1.0-analogRead(pressureSensorp)/1023.0);
        Serial.print(desiredLevel);
        Serial.print("\t");
        Serial.println(pressureLevel);
        delay(5);
      }
    }


    while(!digitalRead(button2p)){
      desiredLevel = desiredLevel_init;
    }

    //////// Reference and Error ///////////
    // desiredLevel = 70.0*analogRead(pot1p)/1023.0;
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
      u_dash = constrain(u, -1.0, 1.0);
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

    //////// Print Level ///////////
    tprint = millis();
    if ((tprint_prev - tprint) >= tprint_interval) {
      tprint_prev = tprint;
      // nanoSerial.println(desiredLevel);
      Serial.print(desiredLevel);
      Serial.print("\t");
      Serial.println(pressureLevel);
    }

    delay(5);
}


