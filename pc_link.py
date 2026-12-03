"""PC 통신 모듈 (Wi-Fi, TCP).

버튼 입력과 초인종 알람을 PC 프로그램에 메시지로 보낸다.
실제 동작(창 내리기, 잠금, 알림 등)은 PC 쪽에서 실행한다.
접속 방향(누가 서버인지), 포트, 메시지 형식은 팀원 코드에 맞춰 정한다.
"""


class PcLink:
    def __init__(self):
        """PC 주소와 포트(config)를 준비한다. 접속은 처음 보낼 때 한다."""
        pass

    def send_button(self, mode, n):
        """현재 모드와 버튼 번호를 PC에 보낸다. 성공하면 True, 실패하면 False."""
        pass

    def send_alarm(self, time_text):
        """초인종 감지 알림과 감지 시각을 PC에 보낸다. 성공하면 True, 실패하면 False."""
        pass

    def close(self):
        """PC와의 연결을 닫는다."""
        pass

    def _connect(self):
        """PC에 TCP로 접속한다. 성공하면 True, 실패하면 False."""
        pass

    def _send(self, message):
        """메시지 한 줄을 보낸다. 연결이 없거나 끊겼으면 한 번 다시 접속해서 보낸다.
        send_button, send_alarm이 공통으로 쓴다."""
        pass
