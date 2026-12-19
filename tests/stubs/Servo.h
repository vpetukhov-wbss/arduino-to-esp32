#pragma once
struct Servo {
  int last = -1;
  void attach(int) {}
  void writeMicroseconds(int x) { last = x; }
};
