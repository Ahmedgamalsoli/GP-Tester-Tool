

class ReadDidHandler:
    """The supported DIDs are defined in the SupportedDIDs dictionary with the DID as the key
    and the length of the response as the value."""
    supportedDIDs = {
        0xF186:1   , # Current Diagnostic session
        # Add more supported DIDs here as needed
    }
    def send_read_did_request(self,*dids):
        """
        This method constructs the Read Data Identifier (DID) request message.
        :param did: The Data Identifier to be read.
        :return: The constructed Read DID request message.
        """
        # Construct the Read DID request message
        final_dids = [0x22]
        for did in dids:
            # Convert the DID to bytes and append to the list
            current_did = did.to_bytes(2, byteorder='big')
            if did in self.supportedDIDs.keys():
                final_dids.extend(current_did)
            else:
                print(f"{current_did} not supported")

        request_message = bytes(final_dids)  # 0x22 is the Read DID request SID
        return request_message



    def handle_read_did_response(self,response):
        '''
        This method handles the response from the ECU after sending a Read DID request.
        :param response: response from the ECU
        :return: dictionary of read DIDs and their corresponding data , None if error occurs
        '''
        dids_read = {} # Initialize the dictionary to store the read DIDs
        data_record = 0
        nrcs = {
            0x13: "Incorrect Message Length or Invalid Format",
            0x33: "Security Access Denied",
            0x22: "Condition Not Correct",
            0x14: "Response Too Long",
            0x31: "Request Out of Range",
        }
        index = 1
        if response[0] == 0x62:
            while index < len(response):
                current_did = (response[index]<<8) | response[index+1]
                index += 2
                if current_did not in self.supportedDIDs:
                    print(f"{hex(current_did)} not supported")
                    return None
                did_length = self.supportedDIDs[current_did]
                for i in range(index, index + did_length):
                    data_record = (data_record << 8) | response[i]
                index += did_length
                dids_read[current_did] = data_record
                data_record = 0

        elif response[0] == 0x7F and response[1] == 0x22:
            print("Negative Response: NRC =", hex(response[2]))
            if response[2] in nrcs:
                print("Error:", nrcs[response[2]])
            else:
                print("Unknown NRC error")
            return None

        else:
            print("Unexpected response")
            return None

        return dids_read

# didHandler  = ReadDidHandler()
# # Example usage
# response = bytes([0x62, 0xF1, 0x86, 0x00, 0xF1, 0x87, 0x00, 0x02,0xF1,0x88,0x00,0x01,0x03])
# did_data = didHandler.handle_read_did_response(response)
# if did_data:
#     for did, data in did_data.items():
#         print(f"DID: {hex(did)}, Data: {hex(data)}")