class MockSocket:
    def __init__(self):
        self.sent_data = []

    def sendall(self, data):
        print("[MOCK SEND] Data sent to ECU:", data.hex(' '))
        self.sent_data.append(data)

    def recv(self, bufsize):
        # Return a mocked response based on last command
        if not self.sent_data:
            return b''

        last_command = self.sent_data[-1]

        if last_command[0] == 0x10:
            session_type = last_command[1]
            # Simulate a Positive Response
            return bytes([0x50, session_type, 0x00, 0x32, 0x01, 0xF4])[:bufsize]
