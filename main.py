"""소리 알림 리모컨 - Pi 메인 프로그램.

detector, buttons가 보내는 이벤트를 받아
light, display, pc_link를 호출한다.
"""

import signal
import sys
import threading
from datetime import datetime

import config as cfg
from buttons import Buttons
from detector import Detector
from display import Display
from light import Light


class App:
    def __init__(self):
        """상태(현재 모드, 알람 여부, 최근 감지 시각)와 각 모듈을 준비한다."""
        self.lock = threading.Lock()    # detector, 타이머가 각자 스레드에서 호출하므로 상태를 보호
        self.alarm_timer = None         # 알람 중이면 Timer, 아니면 None
        self.mode = 0                   # cfg.MODES의 번호
        self.last_detect = None         # 최근 감지 시각 'HH:MM'
        self.light = Light()
        self.detector = Detector(self.on_detect)
        try:
            self.display = Display()
        except Exception as e:          # OLED가 없거나 라이브러리가 없어도 나머지 기능은 동작하게 함
            print(f"OLED를 사용할 수 없습니다 ({e}). 화면 없이 실행합니다.", flush=True)
            self.display = None
        self.buttons = Buttons(self.on_button)   # 만들자마자 입력을 받으므로 다른 모듈보다 나중에 만듦

    def run(self):
        """모듈을 시작하고 프로그램이 끝날 때까지 기다린다."""
        with self.lock:
            self.refresh()
        self.detector.start()
        print("듣는 중...", flush=True)
        threading.Event().wait()    # 감지는 detector 스레드가 하므로 여기서는 기다리기만 함

    # ---------- 알람 흐름 ----------
    def on_detect(self):
        """detector가 초인종을 감지하면 호출된다.
        조명 깜빡임, PC 알림, OLED 표시를 시작하고 cfg.ALARM_SEC 타이머를 건다.
        이미 알람 중이면 타이머만 다시 시작한다."""
        with self.lock:
            again = self.alarm_timer is not None
            if again:
                self.alarm_timer.cancel()       # 알람 중이면 타이머만 다시 시작
            else:
                self.light.blink()
                print(f"PC 알림: 초인종 감지 {datetime.now():%H:%M} (pc_link 완성 후 전송)", flush=True)
            self.alarm_timer = threading.Timer(cfg.ALARM_SEC, self.end_alarm)
            self.alarm_timer.daemon = True
            self.alarm_timer.start()
            self.last_detect = f"{datetime.now():%H:%M}"
            self.refresh()

    def end_alarm(self):
        """타이머가 끝나면 호출된다. 조명을 끄고 OLED를 모드 화면으로 되돌린다."""
        with self.lock:
            # 끝나는 순간 새 감지로 타이머가 바뀌었으면, 이 호출은 옛 타이머이므로 무시
            if threading.current_thread() is not self.alarm_timer:
                return
            self.alarm_timer = None
            self.light.off()
            self.refresh()

    # ---------- 버튼 흐름 ----------
    def on_button(self, n):
        """buttons에서 n번 버튼이 눌리면 호출된다.
        1·2번은 PC로 전송하고, 3번은 모드를 바꾼다."""
        with self.lock:
            if n == 3:
                self.next_mode()
                return
            mode = cfg.MODES[self.mode]
        label = cfg.MODE_LABELS[mode][n - 1]
        print(f"PC 명령: {mode} 모드 {n}번 - {label} (pc_link 완성 후 전송)", flush=True)

    def next_mode(self):
        """몰컴 -> 영상 시청 -> 게임 -> 몰컴 순서로 모드를 바꾼다. self.lock을 잡은 상태에서 호출한다."""
        self.mode = (self.mode + 1) % len(cfg.MODES)
        self.refresh()

    # ---------- 화면 ----------
    def refresh(self):
        """현재 상태에 맞게 OLED를 다시 그린다. self.lock을 잡은 상태에서 호출한다."""
        if self.display is None:
            if self.alarm_timer:
                print(f"OLED: 초인종! {self.last_detect} (OLED 연결 후 표시)", flush=True)
            else:
                recent = f", 최근 감지 {self.last_detect}" if self.last_detect else ""
                print(f"OLED: [{cfg.MODES[self.mode]} 모드]{recent} (OLED 연결 후 표시)", flush=True)
            return
        try:
            if self.alarm_timer:
                self.display.show_alarm(self.last_detect)
            else:
                self.display.show_mode(cfg.MODES[self.mode], self.last_detect)
        except Exception as e:          # 화면 오류(선 빠짐 등)로 알람이 멈추지 않게 함
            print(f"OLED 표시 실패: {e}", flush=True)

    # ---------- 종료 ----------
    def close(self):
        """프로그램이 끝날 때 감지를 멈추고, 조명을 끄고, PC 연결을 닫는다.
        버튼 핀은 프로세스가 끝나면 자동으로 정리되므로 따로 하지 않는다."""
        self.detector.stop()
        with self.lock:
            if self.alarm_timer:
                self.alarm_timer.cancel()
                self.alarm_timer = None
            self.light.off()
            if self.display:
                try:
                    self.display.clear()
                except Exception:
                    pass


def main():
    # systemctl stop 으로 끝낼 때도 finally의 close()가 실행되게 함
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    app = App()
    try:
        app.run()
    except KeyboardInterrupt:
        pass
    finally:
        app.close()


if __name__ == "__main__":
    main()
