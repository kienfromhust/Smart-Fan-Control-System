#include "Arduino.h"
extern "C" {
  #include "tpl_app_config.h"
  #include "tpl_os.h" 
}
#include <SPI.h>
#include "mcp2515.h"

#define ENA 9 
#define IN1 5
#define IN2 6

MCP2515 mcp2515(10); 

volatile int g_Setpoint = 0; 
volatile int g_CurTemp = 0;  
volatile int g_PWM = 0;     

void setup() {  
  
  pinMode(ENA, OUTPUT); 
  pinMode(IN1, OUTPUT); 
  pinMode(IN2, OUTPUT);
  digitalWrite(IN1, HIGH); 
  digitalWrite(IN2, LOW);  
  
  SPI.begin();
  mcp2515.reset();
  mcp2515.setBitrate(CAN_500KBPS, MCP_8MHZ); 
  mcp2515.setNormalMode();  

}

// TASK 1: NHẬN CAN
TASK(Task_Receive) {
  struct can_frame msg;  
  while (mcp2515.readMessage(&msg) == MCP2515::ERROR_OK) {
      if (msg.can_id == 0x200) { 
          g_Setpoint = msg.data[0];         
      }
  }
  TerminateTask();
}

// TASK 2: ĐIỀU KHIỂN MOTOR 
TASK(Task_Ctrl) {
  // 1. Đọc nhiệt độ môi trường 
  int val = analogRead(A0);
  g_CurTemp = map(val, 0, 1023, 0, 100);
  
  // 2. Tính toán sai lệch
  int error = g_CurTemp - g_Setpoint;
  
  // 3. Logic điều khiển tốc độ quạt 
  if (error <= 2) {
      g_PWM = 0; // Tắt quạt nếu nhiệt độ thấp hơn yêu cầu
  } else if (error <= 20) {
      g_PWM = 80; // Quay chậm
  } else if (error <= 40) {
      g_PWM = 150; // Quay vừa
  } else {
      g_PWM = 255; // Quay hết công suất
  }

  // 4. Xuất ra động cơ
  analogWrite(ENA, g_PWM);
  
  TerminateTask();
}

// TASK 3: GỬI CAN 
TASK(Task_Send) {
  struct can_frame f;
  f.can_id = 0x201; 
  f.can_dlc = 8;
  memset(f.data, 0, 8);
  
  f.data[0] = g_CurTemp;
  f.data[1] = g_PWM;
  
  mcp2515.sendMessage(&f);
  
  TerminateTask();
}