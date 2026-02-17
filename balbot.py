import serial
import time
import pygame
from pygame._sdl2 import controller


pygame.init()
controller.init()

if controller.get_count() == 0:
    raise SystemExit("No controller found")

c = controller.Controller(0)
c.init()

PORT = "/dev/rfcomm0"
BAUD = 115200   # change if needed
HZ = 100
DT = 1 / HZ

ser = serial.Serial(
    port=PORT,
    baudrate=BAUD,
    bytesize=serial.EIGHTBITS,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    timeout=1
)

def deadzone(x: float, dz: float = 0.2) -> float:
    if abs(x) < dz:
        return 0.0
    s = 1.0 if x >= 0 else -1.0
    return s * (abs(x) - dz) / (1.0 - dz)


ser.write("@0\r\n".encode("ascii"))

print("Opened", PORT)

try:
    lx0 = c.get_axis(pygame.CONTROLLER_AXIS_LEFTX)
    ly0 = c.get_axis(pygame.CONTROLLER_AXIS_LEFTY)
    rx0 = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTX)
    ry0 = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTY)
    tl0 = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT)
    tr0 = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT)
    G_T = 0.2
    G_S = 0.2
    if (1):
        lx0=0; ly0=0; rx0=0; ry0=0; tl0=0; tr0=0;
    stay = True
    while stay == True:
        pygame.event.pump()

        lx = deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_LEFTX) - lx0 ) / 32768.0 )
        ly = -deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_LEFTY) - ly0 ) / 32768.0 ) * G_T
        rx = deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_RIGHTX) - rx0 ) / 32768.0 ) * G_S
        ry = -deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_RIGHTY) - ry0 ) / 32768.0 )
        tl = deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) - tl0 ) / 32768.0, 0.05 )
        tr = deadzone( ( c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) - tr0    ) / 32768.0, 0.05 )

        a = c.get_button(pygame.CONTROLLER_BUTTON_A)
        b = c.get_button(pygame.CONTROLLER_BUTTON_B)
        x = c.get_button(pygame.CONTROLLER_BUTTON_X)
        y = c.get_button(pygame.CONTROLLER_BUTTON_Y)
        stay = not(x);
        keys = pygame.key.get_pressed()
        #if keys[pygame.K_ESCAPE] or keys[pygame.K_q]:
        #    stay = False


        print(f"LX={lx:+.6f} LY={ly:+.6f}  RX={rx:+.6f} RY={ry:+.6f}  TX={tl:+.6f}  TY={tr:+.6f}  A={a} B={b} X={x} Y={y} ")

        throtcmd = f"T{ly     :.6f}\r\n".encode("ascii")
        steercmd = f"S{rx     :.6f}\r\n".encode("ascii")

        ser.write(throtcmd)
        ser.write(steercmd)
        #print (pitchcmd)



        time.sleep(DT)

except KeyboardInterrupt:
    pass
finally:
    print("quitting!")
    ser.close()
    pygame.quit()