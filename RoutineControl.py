class RoutineControlHandler :
    def __init__(self):
      pass


    def start_routine_Erase_Memory(self,isMassErase,sector, number_of_sectors):
        response =bytes([0x31,0x01,0xFF,0x00,int(isMassErase),int(sector),int(number_of_sectors)])
        return response
        
    def start_routine_Program_Memory(self, size, startAddress,data):
        response =bytes([0x31,0x01,0xFF,0x05,(int(size)>>24)&0xFF,(int(size)>>16)&0xFF,(int(size)>>8)&0xFF,(int(size))&0xFF,
                (int(startAddress,16)>>24)&0xFF,(int(startAddress,16)>>16)&0xFF,(int(startAddress,16)>>8)&0xFF,(int(startAddress,16))&0xFF] )
        response+=data 
        return response
    def Handle_start_routine_erase_memory(self, response):
        if response[0]==0x71 :
            print("Erase Memory has been accomplished")
        elif response[0]==0x7F :
            if response[2]==0x72 :
                print("Erase Memory --------> General Programming Failure")
            elif response[2]==0x33 :
                print("Erase Memory ------> Security Access Denied")
    
    def Handle_start_routine_program_memory(self,response):
        if response[0]==0x71 :
            print("Program Memory has been accomplished")
        elif response[0]==0x7F :
            if response[2]==0x72 :
                print("Program Memory --------> General Programming Failure")
            elif response[2]==0x33 :
                print("Program Memory ------> Security Access Denied")