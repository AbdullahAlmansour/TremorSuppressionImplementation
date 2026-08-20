/////////// Loadcell ///////////
#include <HX711_ADC.h> 
const int DATp = 22; // HX711 Data pin (DOUT)
const int CLKp = 23; // HX711 Clock pin (SCK)
HX711_ADC loadCell(DATp, CLKp);
long force_Raw = 0;

void loadcellInit(){
  unsigned long stabilizingtime = 2000;
  boolean _tare = true;
  loadCell.begin();
  loadCell.start(stabilizingtime, _tare);
  if (loadCell.getTareTimeoutFlag() || loadCell.getSignalTimeoutFlag()) {
    Serial.println("Timeout, check MCU>HX711 wiring and pin designations");
    while (1);
  } else {
    loadCell.setCalFactor(1.0); 
    Serial.println("Startup is complete");
  }
  while (!loadCell.update());
}

///////// Main Start ////////////
void setup() {
  Serial.begin(115200);
  loadcellInit();
}


void loop() {
  if (loadCell.update()) {
    float force = loadCell.getData(); 
    Serial.println(force);
  }
}
///////// Main End ////////////



