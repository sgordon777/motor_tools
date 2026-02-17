import time
import pygame
from pygame._sdl2 import controller


pygame.init()
controller.init()

if controller.get_count() == 0:
    raise SystemExit("No controller found")

c = controller.Controller(0)
c.init()

HZ = 100
DT = 1 / HZ

try:

    lx0 = c.get_axis(pygame.CONTROLLER_AXIS_LEFTX)
    ly0 = c.get_axis(pygame.CONTROLLER_AXIS_LEFTY)
    rx0 = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTX)
    ry0 = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTY)
    tx0 = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT)
    ty0 = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT)       
    while True:
        pygame.event.pump()

        lx = c.get_axis(pygame.CONTROLLER_AXIS_LEFTX) - lx0
        ly = c.get_axis(pygame.CONTROLLER_AXIS_LEFTY) - ly0
        rx = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTX) - rx0
        ry = c.get_axis(pygame.CONTROLLER_AXIS_RIGHTY) - ry0
        tx = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERLEFT) - tx0
        ty = c.get_axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT) - ty0   

        a = c.get_button(pygame.CONTROLLER_BUTTON_A)
        b = c.get_button(pygame.CONTROLLER_BUTTON_B)
        x = c.get_button(pygame.CONTROLLER_BUTTON_X)
        y = c.get_button(pygame.CONTROLLER_BUTTON_Y)

        print(f"LX={lx:+.2f} LY={ly:+.2f}  RX={rx:+.2f} RY={ry:+.2f}  TX={tx:+.2f}  TY={ty:+.2f}  A={a} B={b} X={x} Y={y} ")
        time.sleep(DT)
except KeyboardInterrupt:
    pass
finally:
    pygame.quit()