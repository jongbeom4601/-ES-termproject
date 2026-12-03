"""소리 알림 리모컨 설정값."""

# ---------------- 모드·알람 ----------------
MODES = ["몰컴", "영상 시청", "게임"]   # 3번 버튼을 누를 때마다 이 순서로 바뀜
ALARM_SEC = 5                          # 알람이 울리는 시간(초)

# ---------------- 초인종 감지 ----------------
# analyze_bell.py로 bell.wav, room.wav를 분석해 정한 값
BELL_FREQS = [1020, 1280, 1524, 3048]  # 초인종 주파수(Hz). 딩딩딩 세 음 + 배음
BAND_HZ = 40                           # 각 주파수 ±40Hz를 초인종 대역으로 봄
RATIO_THR = 0.20                       # 대역 비율이 이 값 이상이면 초인종 (평소 최대 0.08, 초인종 0.32 이상)
MIN_DB = -54                           # 이보다 작은 소리는 무시

# ---------------- 마이크 (INMP441) ----------------
MIC_DEVICE = "plughw:2,0"              # arecord -l 에서 확인한 카드 번호
RATE = 48000                           # 샘플링 주파수
BLOCK_SEC = 0.25                       # 한 번에 판정하는 길이 (analyze_bell.py와 같아야 함)
ON_COUNT = 2                           # 연속 몇 번 맞으면 감지로 확정
OFF_COUNT = 4                          # 연속 몇 번 아니면 소리가 끝난 것으로 봄

# ---------------- 핀 (BCM 번호) ----------------
BUTTON_PINS = {1: 5, 2: 6, 3: 13}      # 버튼 번호: GPIO (물리 핀 29, 31, 33)
BUTTON_BOUNCE_SEC = 0.05               # 떨림 방지: 이 시간 안의 반복 입력은 무시
LIGHT_PIN = 17                         # 아크릴 조명 (물리 핀 11)

# ---------------- 조명 ----------------
BLINK_ON_SEC = 0.3                     # 깜빡일 때 켜져 있는 시간(초)
BLINK_OFF_SEC = 0.3                    # 깜빡일 때 꺼져 있는 시간(초)

# ---------------- OLED ----------------
OLED_ADDR = 0x3C                       # i2cdetect -y 1 로 확인
FONT_PATH = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"           # sudo apt install fonts-nanum
FONT_BOLD_PATH = "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
MODE_LABELS = {                        # 모드별 1·2번 버튼 기능 (OLED에 표시)
    "몰컴": ("창 내리기", "잠금"),
    "영상 시청": ("일시정지", "스피커 음소거"),
    "게임": ("일시정지", "마이크 음소거"),
}

# ---------------- PC 통신 ----------------
# 팀원 코드 확인 후 PC IP, 포트를 추가
