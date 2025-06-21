class ECUResetHandler:

    def send_reset_request(self,reset_type):
        """
        This method constructs the reset request message.
        :param reset_type: The type of reset to be performed.
        The reset type can be:
        1: Hard Reset
        2: Key Off/On
        3: Soft Reset
        :return: The constructed reset request message.

        """
        reset_subfunction = {
                1: 0x01,  # Hard Reset
                2: 0x02,  # key off/on
                3: 0x03,  # soft reset
        }
        if reset_type not in reset_subfunction:
            print("Invalid reset type selected.")
            return None
        sub_function = reset_subfunction[reset_type]
        # Construct the reset request message
        request_message = bytes([0x11, sub_function])  # 0x11 is the reset request SID
        return request_message

    def handle_reset_response(self,response):
        '''
        This method handles the response from the ECU after sending a reset request.
        The response can be either a positive response or a negative response.
        Positive Response: 0x51 <resetType>
        Negative Response: 0x7F 0x11 NRC
        '''
        response_id = response[0]
        if response_id == 0x51:
            # Positive Response
            reset_type = response[1]
            reset_type_map = {
                0x01: "Hard Reset",
                0x02: "Key Off/On",
                0x03: "Soft Reset"
            }
            print("Reset Successful:", reset_type_map.get(reset_type), "Code", hex(reset_type))
        elif response_id == 0x7F and response[1] == 0x11:
            # Negative Response
            print("Negative Response: NRC =", hex(response[2]))
            nrc_map = {
                0x12: "Sub-function Not Supported",
                0x33: "Security Access Denied",
                0x22: "Condition Not Correct",
            }
            if response[2] in nrc_map:
                print("Error:", nrc_map[response[2]])

        else:
            print("Unexpected response")
