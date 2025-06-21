class RequestDownlaodHandler:


    def __init__(self):
        self.memory_size = 0
        self.block_length = 0
        self.SERVICE_ID=0x34
        self.RESPONSE_ID = 0x74

    def send_download_request(self, compression, encryption, address, size, addr_length=4, size_length=4):
        # Format Identifier: bits 4-7 = addr len (in bytes), bits 0-3 = size len (in bytes)
        data_format_identifier = ((compression & 0x0F) << 4) | (encryption & 0x0F)
        #compression = (data_format_id >> 4) & 0x0F # 7-4 bits
        #encryption= data_format_id & 0x0F # 0-3 bits
        address_and_length_format_identifier = ((addr_length & 0x0F) << 4) | (size_length & 0x0F)

        address_bytes = address.to_bytes(addr_length, 'big')
        size_bytes = size.to_bytes(size_length, 'big')

        request_message = bytes([
            0x34,
            data_format_identifier,
            address_and_length_format_identifier
        ]) + address_bytes + size_bytes
        return request_message
    
    def handle_download_response(self,response):
        if response[0] == 0x74:
            length_format_identifier = response[1]
            num_bytes = (length_format_identifier >> 4) & 0x0F
            max_block_length = int.from_bytes(response[2:2 + num_bytes], 'big')

            print(f"[+] Positive Response Received: MaxBlockLength = {max_block_length} bytes")
            return max_block_length
        
        elif response[0] == 0x7F and response[1] == 0x34:
            print("Negative Response: NRC =", hex(response[2]))
            return hex(response[2])
        else:
            print("Unexpected response")
            return None


