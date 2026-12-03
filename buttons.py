"""버튼 입력 모듈.

버튼 3개(config.BUTTON_PINS)를 읽어
눌린 버튼 번호(1, 2, 3)로 main에서 받은 콜백을 호출한다.
배선: 버튼 한쪽 다리 -> GPIO 핀, 다른 쪽 다리 -> GND (내부 풀업 사용, 저항 필요 없음)
"""
import traceback

from gpiozero import Button

import config as cfg


class Buttons:
    def __init__(self, callback):
        """눌렸을 때 호출할 함수(main.on_button)를 받고,
        버튼 핀 3개를 입력(내부 풀업, 떨림 방지)으로 설정한다.
        설정이 끝나면 바로 입력을 받기 시작한다."""
        self.callback = callback
        self._buttons = {}
        for n, pin in cfg.BUTTON_PINS.items():
            btn = Button(pin, pull_up=True, bounce_time=cfg.BUTTON_BOUNCE_SEC)
            btn.when_pressed = lambda n=n: self._pressed(n)   # n=n: 각 버튼이 자기 번호를 기억하게 함
            self._buttons[n] = btn   # 객체를 들고 있어야 버튼 감시가 계속됨

    def _pressed(self, n):
        """n번 버튼이 눌렸을 때 호출되어 콜백에 번호를 넘긴다."""
        try:
            self.callback(n)
        except Exception:
            traceback.print_exc()    # 콜백 오류로 버튼 감시가 멈추지 않게 함
