import sys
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
    ser.write("@0\r\n".encode("ascii"))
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

    def __init__(self, cont, ser, intv, parent=None):
        super().__init__()
        uic.loadUi("jmotor.ui", self)

        self.cont = cont
        self.ser = ser
        self.intv = int(intv)

        # Collect LCD widgets into a list for easy looping
        self.lcds = [
            self.lcdNumber,
            self.lcdNumber_2,
            self.lcdNumber_3,
            self.lcdNumber_4,
            self.lcdNumber_5,
            self.lcdNumber_6,
            self.lcdNumber_7,
            self.lcdNumber_8,
        ]

        self.progress_value = 0

        self.buttonBox.accepted.connect(self.on_ok)

        # Timer to automate updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(self.intv) # interval in ms

    def update_display(self):
        pygame.event.pump()
        tl0 = 100.0 * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) / 32768.0
        tr0 = 100.0 * self.cont.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) / 32768.0
        a = self.cont.get_button(pygame.CONTROLLER_BUTTON_A)
        b = self.cont.get_button(pygame.CONTROLLER_BUTTON_B)
        x = self.cont.get_button(pygame.CONTROLLER_BUTTON_X)
        y = self.cont.get_button(pygame.CONTROLLER_BUTTON_Y)

        # Update all LCDs with random values
        for lcd in self.lcds:
            lcd.display(random.randint(0, 9999))

        # Update progress bar
        if (tl0 > tr0):
            t0 = -tl0
        else:
            t0 = tr0

        trigval = int(50 + 0.5*t0)
        self.progressBar.setValue(trigval)

        velcmd = f"M{t0     :.6f}\r\n".encode("ascii")
        ser.write(velcmd)


if __name__ == "__main__":
    port = "/dev/ttyUSB1"
    baud = 921600   # change if needed
    hz = 10
    intv = 1000.0 / hz

    cont = initController()
    ser = initComms(port, baud)
    app = QApplication(sys.argv)
    dialog = AutoDialog(cont, ser, intv)
    dialog.show()
    sys.exit(app.exec_())


