import struct
import binascii


class RequestTransferExitHandler:

    def send_exit_request(self, crc, app_valid=True):
        """
        - 0x37 (SID)
        - 4-byte CRC (big endian)
        - 1-byte app valid flag (0x01 for valid, 0x00 for invalid)
        """
        if not app_valid:
            crc = 0x00000000

        valid_flag = 0x01 if app_valid else 0x00
        request_message = struct.pack(">BIB", 0x37, crc, valid_flag)

        """ For Debugging only """
        print("Sending TransferExit request:")
        i = 0
        while i < 6:
            print(hex(request_message[i]))
            i = i+1
        """ For Debugging only """

        return request_message

    def handle_exit_response(self, response):
        """
        Positive: 0x77
        Negative: 0x7F 0x37 NRC
        """
        if response[0] == 0x77:
            print("TransferExit accepted")
        elif response[0] == 0x7F and response[1] == 0x37:
            nrc = response[2]
            if nrc == 0x24:
                print(" NRC 0x24: Request Sequence Error")
            elif nrc == 0x31:
                print(" NRC 0x31: Request Out of Range")
            elif nrc == 0x72:
                print(" NRC 0x72: General Programming Failure")
            elif nrc == 0x13:
                print(" NRC 0x13: Incorrect Message Length or Invalid Format")
            else:
                print(f" NRC {hex(nrc)}: Unknown Error")
        else:
            print("Unexpected response format")
