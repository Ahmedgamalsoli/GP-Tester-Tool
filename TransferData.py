import binascii
from RequestTransferExit import RequestTransferExitHandler
class TransferDataHandler:
    SERVICE_ID = 0x36
    RESPONSE_ID = 0x76


    def __init__(self):
        self.block_sequence_counter = 1
        self.prev_calculated_crc = 0
        self.crc_accumulator = 0
        self.invalidApp = 0
        self.NRC_FLAG =0

    def calculate_crc32(self,data: bytes) -> int:
        return binascii.crc32(data) & 0xFFFFFFFF  # Mask to ensure 32-bit result
    
    def accumulate_crc32(self, data: bytes):
        self.crc_accumulator = binascii.crc32(data, self.crc_accumulator)

    def get_final_crc(self) -> int:
        return self.crc_accumulator & 0xFFFFFFFF
    
    def send_transfer_data_request(self, data_block: bytes):
        request = bytearray()
        request.append(self.SERVICE_ID)
        request.append(self.block_sequence_counter)
        request += data_block
        return request
    
    def handle_tansfer_data_response(self, response):
        crc=0 
        
        if response[0] == self.RESPONSE_ID:
            i = len(response) -1
            while i > 1:
                crc |=(response[i]<<(8*(len(response) -1-i)))
                i=i-1
#            for byte in response:
#                print(f"{byte:02X}", end=" ")
#            print(hex(self.prev_calculated_crc))
#            print(hex(crc))
            if crc != self.prev_calculated_crc:
                print("ERROR")
                self.invalidApp = 1

            else:
                print(f" Block {response[1]} acknowledged.") 
                self.block_sequence_counter = (self.block_sequence_counter + 1) & 0xFF # counter is limited to 1 byte range
                if self.block_sequence_counter == 0:  # 0 is reserved
                    self.block_sequence_counter = 1

        elif response[0] == 0x7F and response[1] == 0x36:
            print("Negative Response: NRC =", hex(response[2]))
            self.NRC_FLAG =1 
            

        else:
            print("Unexpected response")

    def send_full_firmware(self, firmware_bytes: bytes, block_size: int):
        """
        Splits the firmware into blocks and sends them using TransferData service.
        """
        total_len = len(firmware_bytes)
        offset = 0

        while offset < total_len:
            chunk = firmware_bytes[offset:offset + block_size]
            self.prev_calculated_crc = self.calculate_crc32(chunk)
            if not self.send_transfer_data_request(chunk):
            #if not self.send_transfer_data_block(chunk):
                raise Exception(f"Transfer failed at block {self.block_sequence_counter}")
            offset += block_size

        print("[+] All blocks sent successfully.")