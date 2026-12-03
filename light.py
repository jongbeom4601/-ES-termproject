"""아크릴 조명 모듈.

config.LIGHT_PIN에 연결된 아크릴 조명을 켜고, 끄고, 깜빡인다.
배선: GPIO 핀 -> 저항 -> LED(+) -> LED(-) -> GND
"""
from gpiozero import LED

import config as cfg


class Light:
    def __init__(self):
        """조명 핀을 출력으로 설정하고 꺼진 상태로 시작한다."""
        self.led = LED(cfg.LIGHT_PIN)
        self.led.off()
        self._blinking = False

    def on(self):
        """조명을 계속 켠다. 깜빡이는 중이었으면 깜빡임을 멈추고 켠다."""
        self.led.on()               # gpiozero는 on()을 부르면 깜빡임을 알아서 멈춤
        self._blinking = False

    def blink(self):
        """깜빡임을 시작한다. 이미 깜빡이는 중이면 그대로 둔다.
        깜빡임은 백그라운드에서 돌아가므로 바로 돌아온다."""
        if self._blinking:
            return                  # 다시 시작하면 깜빡임 박자가 끊기므로 그대로 둠
        self.led.blink(on_time=cfg.BLINK_ON_SEC, off_time=cfg.BLINK_OFF_SEC, background=True)
        self._blinking = True

    def off(self):
        """조명을 끈다. 깜빡이는 중이었으면 깜빡임도 멈춘다.
        프로그램 종료 때도 이 함수로 끈다."""
        self.led.off()
        self._blinking = False
