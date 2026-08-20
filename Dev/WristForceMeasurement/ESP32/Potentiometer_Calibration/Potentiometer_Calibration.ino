///////// Potentiometer ////////////
const int Potp = 36; // GPIO pin 36 :: Vp

///////// Main Start ////////////
void setup() {
  Serial.begin(115200);
}

void loop() {
  float potVal = analogRead(Potp)/4095.0; // Normalised 0.0 to 1.0
  Serial.println(potVal); 
  delay(100);
}
///////// Main End ////////////

// Calibration results:
// Angles (anticlockwise with respect to horizontal axis)
// Min angle (0.0 = 0 ADC Reading) == 29.5 degrees 
// Max angle (1.0 = 4095 ADC Read) = 136.1 degrees 
// Mid point (0.505 = 2048 ADC Reading) = 90 degrees
// Full range = 106.6 degrees



