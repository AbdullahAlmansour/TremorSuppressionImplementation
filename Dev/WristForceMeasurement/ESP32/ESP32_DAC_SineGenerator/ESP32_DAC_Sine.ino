#define DAC_PIN 25 // DAC Channel 1 (Use GPIO 26 for DAC Channel 2)
#define PI 3.1415
int sineTable[256]; // Array to store 256 values of the sine wave
float f = 10.0;
float t = 0.0;
float val = 0.0;

void setup() {

}

void loop() {
  t = millis()/1000.0;
  val = 128.0 + 127.0*sin(2*PI*f*t);
  dacWrite(DAC_PIN, val);
}
