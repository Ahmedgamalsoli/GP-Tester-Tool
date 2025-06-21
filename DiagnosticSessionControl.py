class SessionControlHandler:
    def __init__(self):
        self.activeSession = 0x01           # Default session by default

    def send_session_request(self, sessionType):

        session_map = {
            '1': 0x01,  # Default Session
            '2': 0x02,  # Programming Session
            '3': 0x03   # Extended Diagnostic Session
        }

        if sessionType not in session_map:
           print("Invalid session type selected.")
           return None

        sub_function = session_map[sessionType]
        request_message = bytes([0x10, sub_function])               # 0x10 is Diagnostic session control SID
        return request_message

    def handle_session_response(self, response):
        """
        Positive: 0x50 <sessionType> <P2_hi> <P2_lo> <P2*_hi> <P2*_lo>
        Negative: 0x7F 0x10 NRC
        """
        if response[0] == 0x50:
            session = response[1]
            P2 = (response[2] << 8) | response[3]
            P2_star = (response[4] << 8) | response[5]
            self.activeSession = session
            session_name_map = {
                0x01: "Default Session",   # Default Session
                0x02: "Programming Session",  # Programming Session
                0x03: "Extended Diagnostic Session"     # Extended Diagnostic Session
            }
            print("Diagnostic session granted:", session_name_map.get(session), "Code", hex(session))
            print("→ P2: {} ms, P2*: {} ms".format(P2, P2_star))
        elif response[0] == 0x7F and response[1] == 0x10:
            print("Negative Response: NRC =", hex(response[2]))
        else:
            print("Unexpected response")