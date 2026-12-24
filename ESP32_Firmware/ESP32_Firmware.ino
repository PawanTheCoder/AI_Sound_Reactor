#include <WiFi.h>
#include <WebSocketsClient.h>
#include <ArduinoJson.h>
#include <ESP_I2S.h>
#include <Wire.h>
#include <U8g2lib.h>
#include <math.h>
#include "sound_animations.h"

// =====================================================
// 1. NETWORK CONFIGURATION
// =====================================================

// Enter your Wi-Fi credentials here
const char* SSID = "pawanfuke";
const char* PASS = "93725389";

// Enter your computer's local IPv4 address here
const char* SERVER_IP = "192.168.31.166";

const uint16_t SERVER_PORT = 8765;


// =====================================================
// 2. HARDWARE CONFIGURATION
// =====================================================

// INMP441 I2S Microphone
#define PIN_SCK 26
#define PIN_WS  25
#define PIN_SD  33

// External mode-switching push button
// Connect one button terminal to GPIO 18 and the other to GND.
#define PIN_BTN 18

// OLED I2C
#define OLED_SDA 21
#define OLED_SCL 22

// Optional RGB LED (common cathode)
// Set to -1 if not installed
#define PIN_R -1
#define PIN_G -1
#define PIN_B -1


// =====================================================
// 3. OBJECT INITIALIZATION
// =====================================================

U8G2_SH1106_128X64_NONAME_F_HW_I2C oled(
    U8G2_R0,
    U8X8_PIN_NONE
);

WebSocketsClient ws;
I2SClass mic;


// =====================================================
// 5. GLOBAL VARIABLES
// =====================================================

bool speechMode = false;
bool micReady = false;

String label = "";
String committedCaption = "";
String liveCaption = "";

long lastUtt = -1;
long lastSeq = -1;
bool captionLive = false;
bool needsRedraw = false;

int conf = 0;

unsigned long shownAt = 0;
unsigned long captionAt = 0;
unsigned long alarmUntil = 0;
unsigned long lastWifiCheck = 0;

struct DisplaySnapshot {
    bool speechMode;
    bool micReady;
    bool wsConnected;
    bool captionLive;
    bool urgentActive;
    int conf;
    String label;
    String displayText;
};

SemaphoreHandle_t displayMutex = nullptr;
TaskHandle_t displayTaskHandle = nullptr;

void requestRedraw() {
    needsRedraw = true;
    if (displayTaskHandle != nullptr) {
        xTaskNotifyGive(displayTaskHandle);
    }
}

void clearCaptions() {
    if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
    committedCaption = "";
    liveCaption = "";
    lastUtt = -1;
    lastSeq = -1;
    captionLive = false;
    captionAt = 0;
    if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
    requestRedraw();
}


// =====================================================
// 6. SOUND ALERT MANAGEMENT
// =====================================================

bool isUrgent(const String& l) {
    return isUrgentSound(l);
}

bool alarmActive() {
    return isUrgent(label) && millis() < alarmUntil;
}


// =====================================================
// 7. RGB LIGHT CONTROL
// =====================================================

void setColour(int r, int g, int b) {

    if (PIN_R >= 0) analogWrite(PIN_R, r);

    if (PIN_G >= 0) analogWrite(PIN_G, g);

    if (PIN_B >= 0) analogWrite(PIN_B, b);
}


void updateLight() {

    if (alarmActive()) {

        setColour(
            (millis() / 200) % 2 ? 255 : 0,
            0,
            0
        );

        return;
    }

    if (speechMode) {

        setColour(20, 20, 20);

        return;
    }

    int r, g, b;

    getSoundColor(label, r, g, b);

    setColour(r, g, b);
}


// =====================================================
// 8. WEBSOCKET COMMUNICATION
// =====================================================

void sendMode() {

    if (ws.isConnected()) {

        ws.sendTXT(
            speechMode ? "speech" : "sound"
        );
    }
}


void onEvent(
    WStype_t type,
    uint8_t* data,
    size_t len
) {

    if (type == WStype_CONNECTED) {

        Serial.println("WebSocket connected");

        sendMode();
        requestRedraw();

        return;
    }

    if (type == WStype_DISCONNECTED) {

        Serial.println("WebSocket disconnected");
        requestRedraw();

        return;
    }

    if (type != WStype_TEXT) return;


    JsonDocument doc;

    if (deserializeJson(doc, data, len)) return;

    const char* msgType = doc["type"] | "";


    // Remote mode change
    if (strcmp(msgType, "mode") == 0) {

        const char* nextMode = doc["mode"] | "";

        bool nextSpeech = strcmp(nextMode, "speech") == 0;

        if (nextSpeech != speechMode) {
            if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
            speechMode = nextSpeech;
            label = "";
            conf = 0;
            if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
            clearCaptions();

            Serial.println(
                speechMode
                ? "Remote mode: SPEECH"
                : "Remote mode: NATURE"
            );
        }

        return;
    }


    // Speech recognition result (synchronized partials + finals)
    if (strcmp(msgType, "speech") == 0) {

        String text = doc["text"] | "";
        text.trim();
        if (!text.length()) return;

        bool isFinal = doc["final"].is<bool>() ? doc["final"].as<bool>() : true;
        long utt = doc["utt"].is<long>() ? doc["utt"].as<long>() : -1;
        long seq = doc["seq"].is<long>() ? doc["seq"].as<long>() : -1;

        // Ignore stale out-of-order packets from an older sentence or sequence number.
        if (utt >= 0) {
            if (utt < lastUtt) return;
            if (utt == lastUtt && seq >= 0 && seq < lastSeq) return;
            if (utt == lastUtt && seq == lastSeq && !isFinal) return;
            lastUtt = utt;
            lastSeq = seq;
        }

        if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
        if (isFinal) {
            String candidate = committedCaption.length()
                ? (committedCaption + " " + text)
                : text;

            // Keep the screen fresh: once a new sentence would pass 3 OLED lines,
            // clear the old history and start from the new sentence.
            if (committedCaption.length() && candidate.length() > 63) {
                committedCaption = text;
            } else {
                committedCaption = candidate;
            }
            liveCaption = "";
            captionLive = false;
        } else {
            liveCaption = text;
            captionLive = true;
        }

        captionAt = millis();
        shownAt = captionAt;
        if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
        requestRedraw();

        return;
    }


    // Environmental sound classification
    if (strcmp(msgType, "sound") != 0) return;


    String incoming = doc["label"] | "";

    if (
        alarmActive() &&
        isUrgent(label) &&
        !isUrgent(incoming)
    ) {
        return;
    }

    if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
    label = incoming;
    conf = doc["conf"] | 0;
    shownAt = millis();
    if (isUrgent(label)) {
        alarmUntil = millis() + 2000;
    }
    if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
    requestRedraw();
}


// =====================================================
// 10. OLED TEXT WRAPPING (3-line auto-clearing pages)
// =====================================================

void printWrapped(const String& input) {

    const int maxWidth = 126;
    const int maxRows = 3;
    const int lineHeight = 13;
    const int firstBaseline = 26;

    oled.setFont(u8g2_font_6x10_tr);

    String lines[16];
    int lineCount = 0;
    String current = "";

    int i = 0;
    int len = input.length();
    while (i < len && lineCount < 16) {
        while (i < len && input[i] == ' ') i++;
        if (i >= len) break;

        int end = i;
        while (end < len && input[end] != ' ') end++;
        String word = input.substring(i, end);
        i = end;

        String candidate = current.length() ? (current + " " + word) : word;
        if (oled.getStrWidth(candidate.c_str()) <= maxWidth) {
            current = candidate;
        } else {
            if (current.length()) {
                lines[lineCount++] = current;
                current = "";
            }
            // Hard-wrap a single word only if it is wider than the full screen.
            while (word.length() && oled.getStrWidth(word.c_str()) > maxWidth && lineCount < 16) {
                int split = word.length();
                while (split > 1 && oled.getStrWidth(word.substring(0, split).c_str()) > maxWidth) {
                    split--;
                }
                lines[lineCount++] = word.substring(0, split);
                word = word.substring(split);
            }
            current = word;
        }
    }
    if (current.length() && lineCount < 16) {
        lines[lineCount++] = current;
    }

    // Show clean pages of 3 lines: when line 4 begins, clear and start at top.
    int startRow = ((lineCount - 1) / maxRows) * maxRows;
    int visible = min(maxRows, lineCount - startRow);
    for (int r = 0; r < visible; r++) {
        oled.drawStr(
            0,
            firstBaseline + r * lineHeight,
            lines[startRow + r].c_str()
        );
    }
}


// =====================================================
// 11. OLED INTERFACE (non-blocking FreeRTOS task)
// =====================================================

void drawSnapshot(const DisplaySnapshot& snap) {

    int f = millis() / 45;

    oled.clearBuffer();

    oled.setFont(u8g2_font_5x8_tr);


    // Header
    oled.drawStr(
        0,
        8,
        snap.speechMode ? "[SPEECH]" : "[NATURE]"
    );

    if (snap.speechMode && snap.captionLive && (f % 4 < 2)) {
        oled.drawDisc(54, 5, 2);
    }

    oled.drawStr(
        91,
        8,
        snap.wsConnected ? "ONLINE" : "OFFLINE"
    );

    oled.drawHLine(0, 11, 128);


    // Microphone error
    if (!snap.micReady) {

        oled.drawStr(
            30,
            35,
            "MIC ERROR"
        );
    }


    // Emergency sound alert
    else if (snap.urgentActive) {

        oled.setFont(u8g2_font_10x20_tr);

        int x = max(
            0,
            64 - (int)snap.label.length() * 5
        );

        oled.drawStr(
            x,
            34,
            snap.label.c_str()
        );

        oled.setFont(u8g2_font_5x8_tr);

        oled.drawStr(
            24,
            51,
            "LOOK AROUND NOW!"
        );
    }


    // Speech mode
    else if (snap.speechMode) {

        if (snap.displayText.length()) {

            printWrapped(snap.displayText);
        }

        else {

            oled.drawStr(
                30,
                35,
                "Listening..."
            );
        }
    }


    // Nature mode
    else if (snap.label.length()) {

        drawSoundAnimation(oled, snap.label, f);

        String status =
            snap.label + " " + String(snap.conf) + "%";

        oled.drawStr(
            0,
            62,
            status.c_str()
        );
    }


    // Idle state
    else {

        oled.drawStr(
            30,
            35,
            "Listening..."
        );
    }


    oled.sendBuffer();
}

void displayTask(void* param) {
    for (;;) {
        DisplaySnapshot snap;
        xSemaphoreTake(displayMutex, portMAX_DELAY);
        snap.speechMode = speechMode;
        snap.micReady = micReady;
        snap.wsConnected = ws.isConnected();
        snap.captionLive = captionLive;
        snap.urgentActive = isUrgent(label) && millis() < alarmUntil;
        snap.conf = conf;
        snap.label = label;
        snap.displayText = committedCaption;
        if (liveCaption.length()) {
            if (snap.displayText.length()) snap.displayText += " ";
            snap.displayText += liveCaption;
        }
        bool animating = (!snap.speechMode && snap.label.length() > 0 && !snap.urgentActive) ||
                         (snap.speechMode && snap.captionLive);
        needsRedraw = false;
        xSemaphoreGive(displayMutex);

        drawSnapshot(snap);

        // Animate smoothly when active; sleep until woken when idle so I2C never wastes CPU.
        uint32_t waitMs = animating ? 30 : 250;
        ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(waitMs));
    }
}


// =====================================================
// 13. SETUP
// =====================================================

void setup() {

    Serial.begin(115200);

    pinMode(PIN_BTN, INPUT_PULLUP);


    // OLED initialization
    Wire.begin(
        OLED_SDA,
        OLED_SCL
    );

    oled.begin();

    // 800 kHz cuts full-screen SH1106 I2C transfer time roughly in half (~14 ms).
    // If your display shows glitches with long jumper wires, change back to 400000.
    oled.setBusClock(800000);

    oled.clearBuffer();

    oled.setFont(u8g2_font_6x10_tr);

    oled.drawStr(
        15,
        30,
        "INITIALIZING..."
    );

    oled.sendBuffer();


    // Microphone initialization
    mic.setPins(
        PIN_SCK,
        PIN_WS,
        -1,
        PIN_SD
    );

    micReady = mic.begin(
        I2S_MODE_STD,
        16000,
        I2S_DATA_BIT_WIDTH_32BIT,
        I2S_SLOT_MODE_MONO,
        I2S_STD_SLOT_RIGHT
    );

    Serial.println(
        micReady
        ? "Microphone initialized"
        : "Microphone failed"
    );


    // Wi-Fi initialization
    Serial.println("Connecting to Wi-Fi...");

    WiFi.mode(WIFI_STA);

    WiFi.begin(
        SSID,
        PASS
    );

    unsigned long start = millis();

    while (
        WiFi.status() != WL_CONNECTED &&
        millis() - start < 15000
    ) {

        delay(300);

        Serial.print(".");
    }

    if (WiFi.status() == WL_CONNECTED) {

        Serial.println("\nWi-Fi connected");

        Serial.print("ESP32 IP: ");

        Serial.println(WiFi.localIP());
    }

    else {

        Serial.println("\nWi-Fi connection failed");
    }


    // WebSocket initialization
    // Reconnection is handled automatically.
    ws.begin(
        SERVER_IP,
        SERVER_PORT,
        "/"
    );

    ws.onEvent(onEvent);

    ws.setReconnectInterval(2000);

    // Run OLED I2C updates on Core 0 so sendBuffer() never blocks audio or WebSockets.
    displayMutex = xSemaphoreCreateMutex();
    xTaskCreatePinnedToCore(
        displayTask,
        "displayTask",
        8192,
        nullptr,
        1,
        &displayTaskHandle,
        0
    );

    Serial.println("Initialization complete");
}


// =====================================================
// 14. MAIN LOOP
// =====================================================

void loop() {

    // Maintain WebSocket connection
    ws.loop();


    // Wi-Fi reconnection
    if (
        WiFi.status() != WL_CONNECTED &&
        millis() - lastWifiCheck > 10000
    ) {

        lastWifiCheck = millis();

        Serial.println("Reconnecting Wi-Fi...");

        WiFi.reconnect();
    }


    // Shorter 16 ms audio chunks let ws.loop() receive updates twice as often.
    static int32_t raw[256];

    static int16_t pcm[256];


    // Microphone capture
    if (micReady) {

        int n = mic.readBytes(
            (char*)raw,
            sizeof(raw)
        ) / sizeof(int32_t);


        for (int i = 0; i < n; i++) {

            pcm[i] = constrain(
                raw[i] >> 14,
                -32768,
                32767
            );
        }


        if (n > 0) {

            // Stream audio to Python
            if (ws.isConnected()) {

                ws.sendBIN(
                    (uint8_t*)pcm,
                    n * sizeof(int16_t)
                );
            }
        }
    }


    // Physical mode-switching button (debounced)
    // INPUT_PULLUP means: released = HIGH, pressed = LOW.
    static bool lastButtonReading = HIGH;
    static bool stableButtonState = HIGH;
    static unsigned long lastDebounceTime = 0;

    bool buttonReading = digitalRead(PIN_BTN);

    if (buttonReading != lastButtonReading) {
        lastDebounceTime = millis();
    }

    if (millis() - lastDebounceTime >= 40) {
        if (buttonReading != stableButtonState) {
            stableButtonState = buttonReading;

            // Switch modes only once when the button becomes pressed.
            if (stableButtonState == LOW) {
                if (displayMutex != nullptr) {
                    xSemaphoreTake(displayMutex, portMAX_DELAY);
                }

                speechMode = !speechMode;
                label = "";
                conf = 0;

                if (displayMutex != nullptr) {
                    xSemaphoreGive(displayMutex);
                }

                clearCaptions();

                Serial.println(
                    speechMode
                    ? "Mode changed: SPEECH"
                    : "Mode changed: NATURE"
                );

                sendMode();
            }
        }
    }

    lastButtonReading = buttonReading;


    // Fade stale captions back to "Listening..." after 12 s of silence.
    if (
        speechMode &&
        (committedCaption.length() || liveCaption.length()) &&
        millis() - captionAt > 12000
    ) {
        clearCaptions();
    }


    // Alert timeout
    bool urgentNow = isUrgent(label);


    if (
        urgentNow &&
        millis() >= alarmUntil
    ) {

        if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
        label = "";
        if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
        requestRedraw();
    }


    // Sound label timeout
    if (
        !urgentNow &&
        label.length() &&
        millis() - shownAt > 1800
    ) {

        if (displayMutex != nullptr) xSemaphoreTake(displayMutex, portMAX_DELAY);
        label = "";
        if (displayMutex != nullptr) xSemaphoreGive(displayMutex);
        requestRedraw();
    }


    // Update lighting
    updateLight();
}