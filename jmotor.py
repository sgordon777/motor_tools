import sys
import math
import random
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QDialog
from PyQt5.QtCore import QTimer, Qt
import serial
import time
import pygame
from pygame._sdl2 import controller

def initComms(portres, baud):

    ser = serial.Serial(
        port=portres,
        baudrate=baud,
        bytesize=serial.EIGHTBITS,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_ONE,
        timeout=1
    )    
    ser.write("@1\r\n".encode("ascii"))
    time.sleep(0.2)
    ct = ser.in_waiting
    ser.read(ct)

    print("Opened", portres)
    return ser

def closeComms(ser):
    print("quitting!")
    ser.close()

def deadzone(x: float, dz: float = 0.2) -> float:
    if abs(x) < dz:
        return 0.0
    s = 1.0 if x >= 0 else -1.0
    return s * (abs(x) - dz) / (1.0 - dz)

def initController():
    pygame.init()
    controller.init()
    if controller.get_count() == 0:
        raise SystemExit("No controller found")
    c = controller.Controller(0)
    c.init()
    return c



class AutoDialog(QDialog):


    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            print("Escape pressed")
            self.close_common()  # your cleanup
            self.reject()        # close the dialog
        else:
            super().keyPressEvent(event)

    def close_common(self):
        # Stop timer
        self.timer.stop()
        # Clean up serial
        if self.ser:
            closeComms(self.ser)
        # Shut down pygame cleanly
        pygame.quit()

    def on_apply(self):
        print("APPLY pressed")
        try:
            new_max = float(self.lineEdit.text())
            if new_max <= 0:
                raise ValueError("Speed must be positive")
            old = self.maxspeed
            self.maxspeed = new_max
            print(f"Max speed changed: {old:.2f} → {self.maxspeed:.2f} rad/s")
            # Optional: give visual feedback


            self.lineEdit.setStyleSheet("background-color: #e0ffe0;")  # light green
            QTimer.singleShot(1200, lambda: self.lineEdit.setStyleSheet(""))
        except ValueError as e:
            print("Invalid input:", e)
            self.lineEdit.setStyleSheet("background-color: #ffe0e0;")  # light red
            QTimer.singleShot(1500, lambda: self.lineEdit.setStyleSheet(""))
            self.lineEdit.setText(f"{self.maxspeed:.2f}")  # revert


    def on_ok(self):
        print("OK pressed")
        self.close_common()
        # Close dialog
        self.accept()

    def closeEvent(self, event):
        print("Window close requested")
        self.close_common()
        # Accept the close
        event.accept()

    def handle_button_box_click(self, button):
        role = self.buttonBox.buttonRole(button)
        if role == self.buttonBox.AcceptRole:
            self.on_ok()
        elif role == self.buttonBox.ApplyRole:
            self.on_apply()
        elif role == self.buttonBox.RejectRole:
            self.reject()           # or self.on_cancel() if you have one        

    def __init__(self, cont, ser, maxspeed, tc, parent=None):
        super().__init__()
        uic.loadUi("jmotor.ui", self)

        self.cont = cont
        self.ser = ser
        self.maxspeed = maxspeed
        self.intv = 10
        self.TC = tc
        self.fs = 1.0 / (0.05)
        self.t0f = 0.0

        self.alfa1 = 1.0 - math.exp(-1.0/(self.TC*self.fs))
        self.alfa2 = (1.0 - self.alfa1)

        # Collect LCD widgets into a list for easy looping
        self.lcds = [
            self.lcdNumber,
            self.lcdNumber_2,
            self.lcdNumber_3,
            self.lcdNumber_4,
            self.lcdNumber_5,
            self.lcdNumber_6,
            self.lcdNumber_7,
            #self.lcdNumber_8,
        ]

        self.lineEdit.setText(f"{maxspeed:.2f}")

        self.progress_value = 0

        #self.buttonBox.accepted.connect(self.on_ok)
        self.buttonBox.clicked.connect(self.handle_button_box_click)

        # Timer to automate updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(self.intv) # interval in ms


    def update_display(self):
        pygame.event.pump()
        tl0 = self.maxspeed * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) / 32768.0
        tr0 = self.maxspeed * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) / 32768.0
        tl100 = 100.0 * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) / 32768.0
        tr100 = 100.0 * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) / 32768.0
        a = self.cont.get_button(pygame.CONTROLLER_BUTTON_A)
        b = self.cont.get_button(pygame.CONTROLLER_BUTTON_B)
        x = self.cont.get_button(pygame.CONTROLLER_BUTTON_X)
        y = self.cont.get_button(pygame.CONTROLLER_BUTTON_Y)


        # Update progress bar
        t0 = -tl100 if (tl100 > tr100) else tr100
        trigval = int(50 + 0.5*t0)
        self.progressBar.setValue(trigval)

        # Update progress bar
        t0 = -tl0 if (tl0 > tr0) else tr0

        self.t0f = self.alfa1*t0 + self.alfa2*self.t0f

        velcmd = f"M{self.t0f     :.6f}\r\n".encode("ascii")
        ser.write(velcmd)
        time.sleep(0.02)
        ct = ser.in_waiting
        x = ser.read(ct)

        velcmd = f"MMG7\r\n".encode("ascii")
        ser.write(velcmd)
        time.sleep(0.03)
        ct = ser.in_waiting
        x = ser.read(ct)
        input_string = x.decode('utf-8')
        float_values = [float(value) for value in input_string.strip().split(';')]
        #print(float_values)
        #print(x)

        # Update all LCDs with motor values
        i = 0
        for lcd in self.lcds:
            lcd.display(float_values[i])
            i=i+1



if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} /dev/ttyUSB0 921600 100 0.5")
        sys.exit(1)

    port = sys.argv[1]          # struct format string
    baud = int(sys.argv[2])
    maxspeed = float(sys.argv[3])
    tc = float(sys.argv[4])

    cont = initController()
    ser = initComms(port, baud)
    app = QApplication(sys.argv)
    dialog = AutoDialog(cont, ser, maxspeed, tc)
    dialog.show()
    sys.exit(app.exec_())


