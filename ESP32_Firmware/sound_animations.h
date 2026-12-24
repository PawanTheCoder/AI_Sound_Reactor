#pragma once
// Central sound label metadata and OLED animations for AI Sound Reactor.
// Keep labels, urgent flags, and RGB colors in sync with:
//   Backend/ml/sound_categories.py

#include <Arduino.h>
#include <U8g2lib.h>
#include <math.h>

inline bool isUrgentSound(const String& label) {
  return label == "ALARM" || label == "GLASS" || label == "BANG" ||
         label == "SCREAM" || label == "HORN";
}

// Sets RGB LED colour hint (0..255) for the current sound label.
inline void getSoundColor(const String& label, int& r, int& g, int& b) {
  if (label == "RAIN" || label == "WATER") {
    r = 0; g = 0; b = 150;
  } else if (label == "THUNDER") {
    r = 150; g = 0; b = 150;
  } else if (label == "BIRD" || label == "WIND" || label == "INSECT") {
    r = 0; g = 120; b = 40;
  } else if (label == "ANIMAL") {
    r = 40; g = 140; b = 60;
  } else if (label == "FIRE") {
    r = 255; g = 60; b = 0;
  } else if (label == "DOOR" || label == "KNOCK") {
    r = 255; g = 140; b = 0;
  } else if (label == "PHONE") {
    r = 0; g = 150; b = 150;
  } else if (label == "BEEP") {
    r = 255; g = 160; b = 0;
  } else if (label == "BELL" || label == "LAUGH" || label == "CLAP") {
    r = 200; g = 160; b = 0;
  } else if (label == "WHISTLE") {
    r = 0; g = 180; b = 120;
  } else if (label == "MUSIC") {
    r = 120; g = 40; b = 180;
  } else if (label == "BABY") {
    r = 255; g = 80; b = 120;
  } else if (label == "CRY") {
    r = 200; g = 80; b = 140;
  } else if (label == "PLANE" || label == "TYPING") {
    r = 80; g = 120; b = 180;
  } else if (label == "SNORE") {
    r = 100; g = 80; b = 150;
  } else if (label == "MACHINE") {
    r = 100; g = 100; b = 140;
  } else if (label == "TOOLS") {
    r = 200; g = 100; b = 0;
  } else if (isUrgentSound(label)) {
    r = 255; g = 0; b = 0;
  } else if (label.length()) {
    r = 150; g = 80; b = 0;
  } else {
    r = 20; g = 20; b = 20;
  }
}

namespace sound_art {

inline void drawAscii(U8G2& oled, const char* a, const char* b, const char* c) {
  oled.drawStr(34, 24, a);
  oled.drawStr(34, 34, b);
  oled.drawStr(34, 44, c);
}

// Drawing area is y = 11 to 53 on the 128x64 OLED.
inline void drawFallbackWave(U8G2& oled, int f) {
  for (int i = 0; i < 12; i++) {
    int h = 4 + (int)(16.0f * fabsf(sinf((i + f) * 0.55f)));
    oled.drawBox(16 + i * 8, 33 - h, 5, h * 2);
  }
}

inline bool drawUrgentAndAlerts(U8G2& oled, const String& label, int f) {
  int p = f % 4;
  int s = f % 2;

  if (label == "ALARM") {
    oled.drawCircle(64, 32, s ? 18 : 13);
    oled.drawDisc(64, 32, 6);
    if (s) {
      oled.drawLine(36, 18, 44, 24);
      oled.drawLine(92, 18, 84, 24);
      oled.drawLine(34, 32, 43, 32);
      oled.drawLine(94, 32, 85, 32);
    }
  } else if (label == "GLASS") {
    oled.drawTriangle(44, 16, 62, 14, 56, 32);
    oled.drawTriangle(66, 14, 84, 18, 69, 31);
    oled.drawTriangle(48, 34, 60, 35, 42 + p * 2, 50);
    oled.drawTriangle(66, 34, 80, 36, 84 - p * 2, 51);
  } else if (label == "BANG") {
    int r = 6 + p * 5;
    for (int i = 0; i < 8; i++) {
      float a = i * 0.7854f;
      int x1 = 64 + (int)(cosf(a) * (r * 0.4f));
      int y1 = 32 + (int)(sinf(a) * (r * 0.4f));
      int x2 = 64 + (int)(cosf(a) * r);
      int y2 = 32 + (int)(sinf(a) * r);
      oled.drawLine(x1, y1, x2, y2);
    }
    oled.drawDisc(64, 32, 4);
  } else if (label == "SCREAM") {
    oled.drawCircle(46, 32, 15);
    oled.drawDisc(41, 27, 2);
    oled.drawDisc(51, 27, 2);
    oled.drawEllipse(46, 39, 5, s ? 6 : 4);
    for (int i = 0; i <= p; i++) {
      oled.drawCircle(62, 34, 5 + i * 6, U8G2_DRAW_UPPER_RIGHT | U8G2_DRAW_LOWER_RIGHT);
    }
  } else if (label == "HORN") {
    oled.drawBox(34, 29, 16, 8);
    oled.drawTriangle(50, 29, 50, 37, 68, 20);
    oled.drawTriangle(50, 37, 68, 20, 68, 46);
    for (int i = 0; i <= p; i++) {
      oled.drawCircle(72, 33, 4 + i * 5, U8G2_DRAW_UPPER_RIGHT | U8G2_DRAW_LOWER_RIGHT);
    }
  } else if (label == "BEEP") {
    oled.drawRFrame(44, 18, 40, 28, 4);
    oled.drawBox(50, 24, 28, 10);
    if (s) {
      oled.drawCircle(64, 32, 24, U8G2_DRAW_UPPER_LEFT | U8G2_DRAW_LOWER_LEFT);
      oled.drawCircle(64, 32, 24, U8G2_DRAW_UPPER_RIGHT | U8G2_DRAW_LOWER_RIGHT);
    }
  } else if (label == "BELL") {
    int dx = s ? -2 : 2;
    oled.drawDisc(64 + dx, 28, 11, U8G2_DRAW_UPPER_LEFT | U8G2_DRAW_UPPER_RIGHT);
    oled.drawBox(53 + dx, 28, 22, 12);
    oled.drawHLine(48 + dx, 40, 32);
    oled.drawDisc(64 + dx * 2, 44, 3);
    oled.drawDisc(64, 14, 2);
  } else if (label == "CLOCK") {
    oled.drawCircle(64, 32, 18);
    oled.drawDisc(64, 32, 2);
    float a = (f % 12) * 0.5236f;
    oled.drawLine(64, 32, 64 + (int)(sinf(a) * 13), 32 - (int)(cosf(a) * 13));
    oled.drawLine(64, 32, 64, 22);
  } else if (label == "WHISTLE") {
    oled.drawCircle(48, 34, 10);
    oled.drawBox(52, 24, 18, 8);
    for (int i = 0; i < 3; i++) {
      int x = 76 + i * 10 + (f % 5);
      oled.drawLine(x, 22 + (i % 2) * 6, x + 6, 20 + (i % 2) * 6);
    }
  } else if (label == "IMPACT") {
    int r = 4 + p * 5;
    oled.drawDisc(64, 36, 4);
    oled.drawCircle(64, 36, r);
    oled.drawHLine(24, 48, 80);
  } else {
    return false;
  }
  return true;
}

inline bool drawHomeAndHuman(U8G2& oled, const String& label, int f) {
  int p = f % 4;
  int s = f % 2;

  if (label == "KNOCK") {
    oled.drawFrame(48, 12, 28, 42);
    oled.drawDisc(70, 34, 2);
    for (int i = 0; i <= p; i++) {
      oled.drawCircle(40, 30, 3 + i * 4, U8G2_DRAW_UPPER_LEFT | U8G2_DRAW_LOWER_LEFT);
    }
  } else if (label == "DOOR") {
    drawAscii(oled, "   .-.", s ? "  ((o))" : "   (o)", "   '-'");
  } else if (label == "PHONE") {
    int x = s ? 52 : 56;
    oled.drawRFrame(x, 13, 22, 40, 3);
    oled.drawBox(x + 4, 18, 14, 24);
    oled.drawDisc(x + 11, 47, 2);
  } else if (label == "KITCHEN") {
    // Pot with animated rising steam
    oled.drawRBox(44, 30, 40, 18, 3);
    oled.drawHLine(38, 30, 52);
    for (int i = 0; i < 3; i++) {
      int x = 52 + i * 12;
      int dy = (f * 3 + i * 4) % 10;
      oled.drawLine(x, 26 - dy, x + (s ? 2 : -2), 20 - dy);
    }
  } else if (label == "MACHINE") {
    // Rotating fan / gear blades
    oled.drawCircle(64, 32, 18);
    for (int i = 0; i < 4; i++) {
      float a = i * 1.5708f + f * 0.45f;
      oled.drawLine(64, 32, 64 + (int)(cosf(a) * 14), 32 + (int)(sinf(a) * 14));
    }
    oled.drawDisc(64, 32, 4);
  } else if (label == "TOOLS") {
    // Animated swinging hammer
    oled.drawBox(42, 44, 44, 6);
    if (s) {
      oled.drawLine(60, 42, 74, 20);
      oled.drawBox(66, 14, 18, 9);
    } else {
      oled.drawLine(60, 42, 82, 34);
      oled.drawBox(76, 26, 10, 18);
    }
  } else if (label == "SPEECH") {
    drawAscii(oled, "  \\o/", "   |  )))", "  / \\");
  } else if (label == "CROWD") {
    for (int i = 0; i < 3; i++) {
      int x = 40 + i * 24;
      int dy = ((f + i) % 2) ? -2 : 0;
      oled.drawDisc(x, 26 + dy, 5);
      oled.drawRBox(x - 7, 33 + dy, 14, 16, 4);
    }
  } else if (label == "BABY") {
    drawAscii(oled, "  .---.", p < 2 ? " ( T_T )" : " ( >o< )", "  `---'");
  } else if (label == "CRY") {
    oled.drawCircle(64, 32, 18);
    oled.drawLine(54, 26, 60, 26);
    oled.drawLine(68, 26, 74, 26);
    oled.drawCircle(64, 41, 5, U8G2_DRAW_UPPER_LEFT | U8G2_DRAW_UPPER_RIGHT);
    int y = 30 + (f * 4) % 14;
    oled.drawDisc(56, y, 2);
    oled.drawDisc(72, 30 + (f * 4 + 6) % 14, 2);
  } else if (label == "LAUGH") {
    oled.drawCircle(64, 32, 20);
    oled.drawLine(54, 26, 58, 23); oled.drawLine(58, 23, 62, 26);
    oled.drawLine(66, 26, 70, 23); oled.drawLine(70, 23, 74, 26);
    oled.drawDisc(64, 36, s ? 9 : 6, U8G2_DRAW_LOWER_LEFT | U8G2_DRAW_LOWER_RIGHT);
  } else if (label == "COUGH" || label == "SNEEZE") {
    oled.drawCircle(36, 32, 16);
    oled.drawDisc(32, 27, 2); oled.drawDisc(42, 27, 2);
    oled.drawDisc(40, 39, 3);
    for (int i = 0; i < 12; i++) {
      int d = (i * 7 + f * 9) % 60;
      oled.drawPixel(56 + d, 39 + (i % 5 - 2) * d / 8);
    }
  } else if (label == "SNORE") {
    oled.drawFrame(20, 40, 60, 12);
    oled.drawDisc(32, 36, 6);
    for (int i = 0; i <= p && i < 3; i++) {
      oled.drawStr(48 + i * 14, 34 - i * 9, "Z");
    }
  } else if (label == "CLAP") {
    int g = s ? 2 : 14;
    oled.drawRBox(64 - g - 10, 22, 10, 26, 4);
    oled.drawRBox(64 + g, 22, 10, 26, 4);
    if (s) {
      oled.drawLine(64, 12, 64, 19);
      oled.drawLine(52, 13, 57, 20);
      oled.drawLine(76, 13, 71, 20);
    }
  } else if (label == "STEPS") {
    for (int i = 0; i <= p; i++) {
      oled.drawFilledEllipse(24 + i * 27, i % 2 ? 22 : 42, 9, 5);
    }
  } else if (label == "TYPING") {
    for (int r = 0; r < 3; r++) {
      for (int c = 0; c < 9; c++) {
        if ((r * 9 + c) == (f * 7) % 27) oled.drawBox(20 + c * 10, 18 + r * 11, 8, 8);
        else oled.drawFrame(20 + c * 10, 18 + r * 11, 8, 8);
      }
    }
  } else if (label == "MUSIC") {
    for (int i = 0; i < 16; i++) {
      int h = 4 + (i * 11 + f * 13) % 36;
      oled.drawBox(i * 8, 52 - h, 6, h);
    }
  } else {
    return false;
  }
  return true;
}

inline bool drawNatureAndAnimals(U8G2& oled, const String& label, int f) {
  int s = f % 2;

  if (label == "RAIN" || label == "THUNDER") {
    for (int i = 0; i < 14; i++) {
      int x = (i * 37) % 128;
      int y = 14 + (i * 13 + f * 6) % 36;
      oled.drawLine(x, y, x - 2, y + 5);
    }
    if (label == "THUNDER" && f % 6 < 2) {
      oled.drawLine(70, 12, 55, 32);
      oled.drawLine(55, 32, 68, 32);
      oled.drawLine(68, 32, 54, 52);
    }
  } else if (label == "WATER" || label == "WIND") {
    for (int x = 0; x < 128; x++) {
      for (int k = 0; k < 3; k++) {
        oled.drawPixel(x, 20 + k * 12 + (int)(4 * sinf((x + f * 8 + k * 20) / 10.0f)));
      }
    }
  } else if (label == "FIRE") {
    for (int i = 0; i < 7; i++) {
      int x = 28 + i * 11;
      int h = 14 + (i * 17 + f * 9) % 26;
      oled.drawTriangle(x - 7, 52, x + 7, 52, x, 52 - h);
    }
  } else if (label == "BIRD") {
    int wing = s ? -8 : 6;
    for (int i = 0; i < 3; i++) {
      int x = (f * 5 + i * 45) % 140 - 6;
      int y = 22 + i * 10;
      oled.drawLine(x - 8, y + wing, x, y);
      oled.drawLine(x, y, x + 8, y + wing);
    }
  } else if (label == "DOG") {
    drawAscii(oled, " / \\__", "(    @\\___", f % 4 < 2 ? " /      O WOOF" : " /      O");
  } else if (label == "CAT") {
    drawAscii(oled, " /\\_/\\", f % 6 ? "( o.o )" : "( -.- )", " > ^ <");
  } else if (label == "COW") {
    oled.drawRFrame(48, 20, 32, 30, 6);
    oled.drawLine(48, 22, 40, 13); oled.drawLine(80, 22, 88, 13);
    oled.drawDisc(57, 29, 2); oled.drawDisc(71, 29, 2);
    oled.drawEllipse(64, 42, 12, 6);
    if (s) oled.drawStr(94, 30, "MOO");
  } else if (label == "ROOSTER") {
    oled.drawDisc(56, 40, 11);
    oled.drawDisc(68, 26, 7);
    oled.drawTriangle(74, 24, 74, 30, s ? 86 : 82, 27);
    oled.drawDisc(66, 17, 3); oled.drawDisc(72, 18, 3);
    oled.drawLine(46, 38, 34, 24); oled.drawLine(46, 42, 32, 34);
  } else if (label == "INSECT") {
    int x = 20 + (f * 11) % 90, y = 30 + (s ? -8 : 8);
    oled.drawFilledEllipse(x, y, 5, 3);
    oled.drawEllipse(x - 2, y - 5, 3, s ? 2 : 4);
    oled.drawEllipse(x + 3, y - 5, 3, s ? 4 : 2);
  } else if (label == "ANIMAL") {
    // Paw print bouncing softly
    int dy = s ? -3 : 3;
    oled.drawFilledEllipse(64, 38 + dy, 9, 7);
    oled.drawDisc(52, 26 + dy, 4);
    oled.drawDisc(60, 20 + dy, 4);
    oled.drawDisc(68, 20 + dy, 4);
    oled.drawDisc(76, 26 + dy, 4);
  } else {
    return false;
  }
  return true;
}

inline bool drawTransport(U8G2& oled, const String& label, int f) {
  if (label == "TRAIN") {
    int x = (f * 6) % 190 - 60;
    for (int i = 0; i < 2; i++) {
      oled.drawFrame(x + i * 30, 26, 27, 18);
      oled.drawBox(x + i * 30 + 5, 30, 7, 6);
      oled.drawDisc(x + i * 30 + 6, 47, 3);
      oled.drawDisc(x + i * 30 + 21, 47, 3);
    }
    oled.drawHLine(0, 51, 128);
  } else if (label == "PLANE") {
    int x = (f * 5) % 170 - 20;
    oled.drawBox(x, 30, 26, 4);
    oled.drawTriangle(x + 10, 30, x + 18, 30, x + 4, 16);
    oled.drawTriangle(x + 10, 33, x + 18, 33, x + 4, 48);
    oled.drawTriangle(x, 30, x + 6, 30, x, 22);
  } else if (label == "VEHICLE" || label == "BIKE") {
    int x = (f * 6) % 160 - 40;
    if (label == "VEHICLE") {
      oled.drawBox(x, 32, 36, 10);
      oled.drawFrame(x + 8, 23, 20, 10);
    } else {
      oled.drawLine(x + 6, 44, x + 16, 32);
      oled.drawLine(x + 16, 32, x + 30, 44);
      oled.drawLine(x + 16, 32, x + 28, 28);
    }
    oled.drawCircle(x + 7, 45, 5);
    oled.drawCircle(x + 29, 45, 5);
    oled.drawHLine(0, 52, 128);
  } else {
    return false;
  }
  return true;
}

}  // namespace sound_art

// Main animation dispatcher. Always falls back to an animated sound wave.
inline void drawSoundAnimation(U8G2& oled, const String& label, int f) {
  if (sound_art::drawUrgentAndAlerts(oled, label, f)) return;
  if (sound_art::drawHomeAndHuman(oled, label, f)) return;
  if (sound_art::drawNatureAndAnimals(oled, label, f)) return;
  if (sound_art::drawTransport(oled, label, f)) return;
  sound_art::drawFallbackWave(oled, f);
}
