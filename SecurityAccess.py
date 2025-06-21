from mbedtls import  cipher
import time
class SecurityAccessHandler :
    def __init__w(self):
        self.SecuritylvlGranted = 0 #LOCKED

    def send_security_access(self, level):
        # Construct the security access request message
        if level =="1":
            level = 0x01
        elif level == "2":
            level = 0x03
        elif level == "3":
            level = 0x05
        request_message = bytes([0x27, level])
        return request_message
    def receive_seed_send_key(self, response):
        if(response[0] == 0x27):
            lvl = response[1]
            #seed =((response[2] << 24) & 0xFF000000) |((response[3] << 16) & 0xFF000000) |((response[4] << 8) & 0xFF00) |(response[5] & 0xFF)
            seed = bytes([
                response[2], response[3], response[4], response[5]
            ])  # Get 4 bytes from index 2 to 5
            # 128-bit AES key as bytes
            key = bytes([
                0x00, 0x11, 0x22, 0x33,
                0x44, 0x55, 0x66, 0x77,
                0x88, 0x99, 0xaa, 0xbb,
                0xcc, 0xdd, 0xee, 0xff
            ])
            # 16-byte IV from string (must be bytes)
            iv = bytes([
                0x00, 0x11, 0x22, 
                0x33, 0xAA, 0xBB, 
                0xCC, 0xDD, 0xEE, 
                0xFF, 0xFF, 0xFF
            ])
             
            c=cipher.AES.new(key, cipher.MODE_GCM, iv, b"")
            print (seed)
            if (seed == b'\x00\x00\x00\x00'):
                response = 0     # Do NOT RESPOND--> You already supports the same Security Level
                print ("Already supports the same Security Level")
                return 313 
            else :
                encrypted,GCMtag= c.encrypt(seed)
                print (encrypted)
                print("Length of the GCMTag : ")
                print (len(GCMtag))
                print(GCMtag)

                sendKeyResponse=[0] * 18
                sendKeyResponse [0]=0x27
                sendKeyResponse[1] = lvl+1
                for i in range (0,16) :
                    sendKeyResponse[i+2] = GCMtag[i]
                

                
                
                
            return bytes(sendKeyResponse)
        else:
            return 313 
            
        
    def send_WRONG_SUBFUNCTION(self):
        # Construct the security access request message
        request_message =bytes( [0x27, 0xFF] )
        return request_message
    

    def HandleError_OR_ACCEPTANCE (self,response):
        if(response[0]==0x67):
            # Handle error response
            temp=0
            if  2==response[1]  :
                temp=1
            elif 4==response[1] :
                temp=2
            elif 6==response[1] :
                temp=3 

                

            print("Security Level granted : ", temp)
            self.SecuritylvlGranted = temp
        elif (response[0]==0x7F):
            if(response[2]==0x35):
                # Handle negative response
                print("Security Level NOT granted : INVALID KEY")
            elif (response[2]==0x22):
                print("Conditions are Not Correct: you can't use  security acess service while you are in Default session")
            elif (response[0]==0x36):
                print("Security Level NOT granted : Exceeded Number of Attempts")
                # Wait for 1 second
                time.sleep(1)
