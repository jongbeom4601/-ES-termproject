"""OLED 화면 모듈 (0.96인치 SSD1306, I2C).

main이 정한 상태를 받아 화면을 그린다.
무엇을 보여줄지는 main.refresh()가 정하고, 이 모듈은 그리기만 한다.
필요: sudo apt install python3-pil fonts-nanum
      pip install luma.oled --break-system-packages
"""
from PIL import Image, ImageDraw, ImageFont

import config as cfg


class Display:
    def __init__(self, device=None):
        """I2C로 OLED(config.OLED_ADDR)를 연결하고 한글 폰트를 불러온다.
        device를 넘기면 그 장치에 그린다 (PC에서 미리 보기 할 때 사용)."""
        if device is None:
            from luma.core.interface.serial import i2c
            from luma.oled.device import ssd1306
            device = ssd1306(i2c(port=1, address=cfg.OLED_ADDR), width=128, height=64)
        self.device = device
        self._fonts = {}

    def show_mode(self, mode, last_detect=None):
        """기본 화면: 현재 모드, '듣는 중', 1·2번 버튼 기능, 최근 감지 시각을 표시한다.
        last_detect가 None이면 최근 감지 줄은 비운다."""
        b1, b2 = cfg.MODE_LABELS[mode]
        self._draw([
            (f"[{mode} 모드]", 13, True, "left"),
            ("듣는 중...", 11, False, "left"),
            (f"1: {b1}", 11, False, "left"),
            (f"2: {b2}", 11, False, "left"),
            (f"최근 감지 {last_detect}" if last_detect else "", 11, False, "left"),
        ])

    def show_alarm(self, time_text):
        """알람 화면: '초인종 감지 15:20'처럼 크게 표시한다."""
        self._draw([
            ("초인종!", 26, True, "center"),
            (time_text, 20, False, "center"),
        ])

    def show_warning(self, text):
        """경고 화면: 'PC 연결 끊김' 같은 문구를 표시한다."""
        self._draw([
            ("! 경고", 18, True, "center"),
            (text, 13, False, "center"),
        ])

    def clear(self):
        """화면을 지운다. 프로그램 종료 때 사용한다."""
        self.device.clear()

    def _font(self, size, bold):
        key = (size, bold)
        if key not in self._fonts:
            self._fonts[key] = ImageFont.truetype(cfg.FONT_BOLD_PATH if bold else cfg.FONT_PATH, size)
        return self._fonts[key]

    def _draw(self, lines):
        """여러 줄의 글자를 받아 실제로 OLED에 그린다. 위 show_ 함수들이 공통으로 쓴다.
        lines: (글자, 크기, 굵게, 정렬) 목록. 전체를 세로 가운데에 맞춘다."""
        w, h = self.device.width, self.device.height
        img = Image.new("1", (w, h))
        draw = ImageDraw.Draw(img)
        # 폰트마다 글자 위쪽 여백이 달라서, 실제 글자 높이로 줄 간격을 잡는다.
        boxes = [self._font(size, bold).getbbox("한글Ag") for _, size, bold, _ in lines]
        heights = [bottom - top for _, top, _, bottom in boxes]
        gap = max(0, min(2, (h - sum(heights)) // max(1, len(lines) - 1)))
        y = max(0, (h - sum(heights) - gap * (len(lines) - 1)) // 2)
        for (text, size, bold, align), (_, top, _, _), lh in zip(lines, boxes, heights):
            font = self._font(size, bold)
            x = 0
            if align == "center":
                x = (w - draw.textlength(text, font=font)) // 2
            draw.text((x, y - top), text, font=font, fill=1)
            y += lh + gap
        self.device.display(img)
