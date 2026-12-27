// Arduino Nano + HW-504 joystick -> USB uzerinden bilgisayardaki oyuna veri yollar
// Baglanti: GND->GND  +5V->5V  VRx->A0  VRy->A1  SW->D2
// Her satir: x,y,buton   (ornek: 512,498,0)   x,y: 0-1023   buton: basiliyken 1

const int PIN_X  = A0;
const int PIN_Y  = A1;
const int PIN_SW = 2;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SW, INPUT_PULLUP);   // direnc gerekmez, basilinca LOW olur
}

void loop() {
  int x = analogRead(PIN_X);
  int y = analogRead(PIN_Y);
  int buton = (digitalRead(PIN_SW) == LOW) ? 1 : 0;

  Serial.print(x);
  Serial.print(',');
  Serial.print(y);
  Serial.print(',');
  Serial.println(buton);

  delay(20);                       // saniyede yaklasik 50 veri
}
