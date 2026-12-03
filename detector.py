"""소리 감지 모듈 (주파수 기준).

마이크(INMP441) 소리를 짧은 구간씩 FFT로 분석해
초인종 주파수 대역이 충분히 강하면 초인종 소리로 본다.
여러 구간에서 연속으로 맞으면 감지로 확정하고 main에서 받은 콜백을 호출한다.
"""
import subprocess
import threading
import traceback

import numpy as np

import config as cfg

BLOCK = int(cfg.RATE * cfg.BLOCK_SEC)      # 한 구간의 샘플 수
FMIN, FMAX = 200, 8000                     # 비율 계산에 쓰는 전체 범위 (analyze_bell.py와 같음)
SKIP_SEC = 0.5                             # arecord 시작 직후 잡음 구간은 버림

# 블록 길이가 항상 같으므로 주파수 표와 대역 위치는 처음에 한 번만 계산한다.
_FREQS = np.fft.rfftfreq(BLOCK, 1 / cfg.RATE)
_WINDOW = np.hanning(BLOCK)
_IN_RANGE = (_FREQS >= FMIN) & (_FREQS <= FMAX)
_IN_BAND = np.zeros_like(_IN_RANGE)
for _f in cfg.BELL_FREQS:
    _IN_BAND |= np.abs(_FREQS - _f) <= cfg.BAND_HZ
_IN_BAND &= _IN_RANGE


# ---------------- 판정 함수 ----------------
def _level_db(x):
    """한 구간의 음량(dBFS)."""
    x = x - x.mean()
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def band_ratio(x):
    """한 구간 파형을 FFT로 분석해, 전체 소리 중 초인종 주파수 대역이 차지하는 비율을 돌려준다."""
    power = np.abs(np.fft.rfft((x - x.mean()) * _WINDOW)) ** 2
    return power[_IN_BAND].sum() / (power[_IN_RANGE].sum() + 1e-20)


def is_bell(x):
    """한 구간이 초인종 소리인지 판정한다.
    너무 작은 소리는 제외하고, band_ratio()가 기준 이상이면 True."""
    return _level_db(x) >= cfg.MIN_DB and band_ratio(x) >= cfg.RATIO_THR


# ---------------- 감지기 ----------------
class Detector:
    def __init__(self, callback):
        """감지했을 때 호출할 함수(main.on_detect)를 받는다."""
        self.callback = callback
        self._thread = None
        self._stop = threading.Event()
        self._proc = None
        self._hits = 0          # 연속으로 맞은 횟수
        self._misses = 0        # 연속으로 아닌 횟수
        self._active = False    # 지금 초인종 소리가 이어지는 중인지

    def start(self):
        """_loop()를 별도 스레드에서 시작한다. main이 멈추지 않게 하기 위함."""
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        """감지 스레드를 멈추고 마이크를 닫는다."""
        self._stop.set()
        if self._proc:
            self._proc.terminate()
        if self._thread:
            self._thread.join(timeout=2)

    def _loop(self):
        """_read_block()으로 구간을 읽고 is_bell()로 판정한 뒤,
        _confirm()이 새 감지라고 하면 콜백을 호출한다."""
        cmd = ["arecord", "-q", "-D", cfg.MIC_DEVICE, "-c", "2", "-r", str(cfg.RATE),
               "-f", "S32_LE", "-t", "raw"]
        self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        try:
            self._proc.stdout.read(int(SKIP_SEC * cfg.RATE) * 8)
            while not self._stop.is_set():
                x = self._read_block()
                if x is None:
                    if not self._stop.is_set():
                        print("마이크 입력이 끊겼습니다. arecord -l 과 MIC_DEVICE를 확인하세요.")
                    break
                if self._confirm(is_bell(x)):
                    try:
                        self.callback()
                    except Exception:
                        traceback.print_exc()   # 콜백 오류로 감지가 멈추지 않게 함
        finally:
            self._proc.terminate()
            self._proc.wait()

    def _read_block(self):
        """마이크에서 한 구간(예: 0.25초)의 파형을 읽어 -1~1 값으로 돌려준다."""
        raw = self._proc.stdout.read(BLOCK * 8)     # 2채널 x 4바이트
        if len(raw) < BLOCK * 8:
            return None
        x = np.frombuffer(raw, "<i4").reshape(-1, 2)[:, 0]   # L/R=GND라 왼쪽 채널만 사용
        return x.astype(np.float64) / 2 ** 31

    def _confirm(self, hit):
        """구간별 판정 결과를 모아, 연속으로 맞으면 감지로 확정한다.
        감지가 새로 시작된 순간에만 True를 돌려준다 (소리가 이어지는 동안은 한 번만)."""
        if hit:
            self._hits += 1
            self._misses = 0
        else:
            self._misses += 1
            self._hits = 0

        if not self._active and self._hits >= cfg.ON_COUNT:
            self._active = True
            return True
        if self._active and self._misses >= cfg.OFF_COUNT:
            self._active = False
        return False
