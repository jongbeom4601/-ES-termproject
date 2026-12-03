# 소리 알림 리모컨

라즈베리파이 5가 초인종 소리를 듣고 아크릴 조명과 OLED로 알려 주는 장치입니다.
버튼 3개로 PC를 제어합니다 (3번 버튼으로 모드 변경).

| 모드 | 1번 버튼 | 2번 버튼 |
|---|---|---|
| 몰컴 | 창 내리기 | 잠금 |
| 영상 시청 | 일시정지 | 스피커 음소거 |
| 게임 | 일시정지 | 마이크 음소거 |

## 파일

| 파일 | 역할 |
|---|---|
| `main.py` | 상태 관리, 모듈 연결 |
| `config.py` | 설정값 (핀, 초인종 주파수, 알람 시간 등) |
| `detector.py` | INMP441 마이크로 초인종 감지 (FFT 주파수 대역 비율) |
| `buttons.py` | 버튼 3개 입력 |
| `light.py` | 아크릴 조명 켜기·끄기·깜빡이기 |
| `display.py` | OLED(SSD1306) 화면 |
| `pc_link.py` | PC와 TCP 통신 (작성 중) |

## 배선 (물리 핀 번호)

| 부품 | 연결 |
|---|---|
| INMP441 | VDD 1(3.3V), GND 6, SCK 12, WS 35, SD 38, L/R 39(GND) |
| 아크릴 조명 | 11(GPIO17) → 저항 220Ω → LED → 9(GND) |
| 버튼 1·2·3 | 29(GPIO5), 31(GPIO6), 33(GPIO13) ↔ GND |
| OLED | VCC 3.3V, GND 14, SDA 3, SCL 5 |

## 설치 (Raspberry Pi OS)

`/boot/firmware/config.txt`에 `dtoverlay=googlevoicehat-soundcard`를 추가하고, `raspi-config`에서 I2C를 켭니다.

```bash
sudo apt install -y python3-numpy python3-gpiozero python3-lgpio python3-pil fonts-nanum
pip install luma.oled --break-system-packages
python3 main.py
```
