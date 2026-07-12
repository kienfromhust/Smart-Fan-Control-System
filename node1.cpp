#include "Arduino.h"
extern "C" {
  #include "tpl_app_config.h"
  #include "tpl_os.h" 
}
#include <SPI.h>
#include "mcp2515.h"

MCP2515 mcp2515(10); 

volatile int g_Setpoint = 0;
volatile int g_Cur = 0;
volatile int g_PWM = 0;

void setup() {
  Serial.begin(9600);
  SPI.begin();
  
  mcp2515.reset();
  mcp2515.setBitrate(CAN_500KBPS, MCP_8MHZ); 
  mcp2515.setNormalMode(); 

}

// TASK 1: Chỉ đọc biến trở 
TASK(Task_ReadPot) {
  int raw = analogRead(A0);
  g_Setpoint = map(raw, 0, 1023, 0, 100);
  TerminateTask();
}

// TASK 2: Xử lý CAN
TASK(Task_CAN) {
  // 1. PHẦN GỬI: Gửi Setpoint đi Node 2
  struct can_frame f_send;
  f_send.can_id = 0x200; 
  f_send.can_dlc = 8;
  memset(f_send.data, 0, 8); 
  f_send.data[0] = g_Setpoint;
  
  mcp2515.sendMessage(&f_send); 

  // 2. PHẦN NHẬN (POLLING): Kiểm tra xem có phản hồi không
  struct can_frame f_recv;
  // Vòng lặp này giúp đọc hết các tin nhắn bị kẹt trong bộ đệm (nếu có)
  while (mcp2515.readMessage(&f_recv) == MCP2515::ERROR_OK) {
      if (f_recv.can_id == 0x201) { 
          g_Cur = f_recv.data[0];
          g_PWM = f_recv.data[1];
      }
  }

  TerminateTask();
}

// TASK 3: In ra Serial cho Python 
TASK(Task_Serial) {
  Serial.print("S:"); Serial.print(g_Setpoint);
  Serial.print(",C:"); Serial.print(g_Cur);
  Serial.print(",P:"); Serial.println(g_PWM);
  TerminateTask();
}