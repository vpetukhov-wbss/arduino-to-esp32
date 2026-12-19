// Feed the real UNO loop functions simulated time, keys, ADC and echo.
#include <cassert>
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <iostream>
#include "stubs/Servo.h"
using byte = uint8_t;
constexpr int LOW=0,HIGH=1,INPUT=2,INPUT_PULLUP=3,OUTPUT=4,A0=14;
#define F(x) x
unsigned long tick, echo;
int adc=0, keyValue=1, beeps=0;
unsigned long millis(){return tick;}
void delayMicroseconds(int){}
int digitalRead(int){return keyValue;}
int analogRead(int){return adc;}
unsigned long pulseIn(int,int,unsigned long){return echo;}
void pinMode(int,int){}
void digitalWrite(int,int){}
void noTone(int){}
void tone(int,int,int){++beeps;}
template<typename T> T constrain(T x,T a,T b){return std::clamp(x,a,b);}
struct {
  void begin(int){}
  template<typename... T> void print(T...){}
  template<typename... T> void println(T...){}
} Serial;
namespace light {
#include "../firmware/LightWatch/LightWatch.ino"
}
namespace bin {
#include "../firmware/BinGauge/BinGauge.ino"
}
namespace gate {
#include "../firmware/Gate/Gate.ino"
}
int main(){
  light::setup();
  tick=50;adc=610;light::loop();assert(light::bright);
  tick=1050;adc=550;light::loop();assert(light::brightMs==1000);
  tick=1100;adc=499;light::loop();assert(!light::bright);
  tick=1150;keyValue=0;light::loop();assert(light::brightMs==0);
  bin::setup();
  tick=2000;echo=10*58;bin::loop();assert(bin::full && beeps==1);
  tick+=250;echo=12*58;bin::loop();assert(bin::full);
  tick+=250;echo=16*58;bin::loop();assert(!bin::full);
  tick+=250;echo=0;bin::loop();assert(!bin::full && beeps==1);
  keyValue=1;gate::setup();assert(gate::arm.last==1300);
  tick=3000;keyValue=0;gate::loop();
  tick=3010;keyValue=1;gate::loop();
  tick=3020;keyValue=0;gate::loop();
  tick=3054;gate::loop();assert(!gate::opened);
  tick=3055;gate::loop();assert(gate::opened && gate::arm.last==1700);
  tick=6054;gate::loop();assert(gate::opened);
  tick=6055;gate::loop();assert(!gate::opened && gate::count==1);
  tick=7000;gate::loop();assert(!gate::opened && gate::count==1);
  uint32_t before=0xfffffff0,after=0x22;
  assert(uint32_t(after-before)==50);
  std::cout<<"UNO simulation OK\n";
}
