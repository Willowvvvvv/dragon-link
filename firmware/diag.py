import time, gc
import M5
from M5 import BtnA, BtnB
from machine import Pin

M5.begin()
display = M5.Display

p37 = Pin(37, Pin.IN, Pin.PULL_UP)
p39 = Pin(39, Pin.IN, Pin.PULL_UP)

a_cnt = 0
b_cnt = 0
tick = 0

while True:
    M5.update()
    a_api = BtnA.isPressed()
    b_api = BtnB.isPressed()
    a_gpio = not p37.value()
    b_gpio = not p39.value()
    a_was = BtnA.wasPressed()
    b_was = BtnB.wasPressed()
    if a_was:
        a_cnt += 1
    if b_was:
        b_cnt += 1
    if tick % 5 == 0:
        display.fillScreen(0x0000)
        display.setTextColor(0xFFFF)
        display.setTextSize(2)
        display.drawString("BTN TEST", 10, 4)
        display.setTextSize(1.5)
        y = 40
        display.setTextColor(0x07E0 if a_api else 0xF800)
        display.drawString("A pressed:" + str(a_api), 4, y); y += 22
        display.setTextColor(0x07E0 if b_api else 0xF800)
        display.drawString("B pressed:" + str(b_api), 4, y); y += 22
        display.setTextColor(0x07E0 if a_gpio else 0xF800)
        display.drawString("GPIO37(A):" + str(a_gpio), 4, y); y += 22
        display.setTextColor(0x07E0 if b_gpio else 0xF800)
        display.drawString("GPIO39(B):" + str(b_gpio), 4, y); y += 22
        display.setTextColor(0xFFE0)
        display.drawString("A cnt:" + str(a_cnt), 4, y); y += 22
        display.drawString("B cnt:" + str(b_cnt), 4, y); y += 22
        display.setTextColor(0x867F)
        display.drawString("tick:" + str(tick), 4, y)
    tick += 1
    time.sleep_ms(50)
