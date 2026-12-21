# Danh mục linh kiện (BOM) và bảng đấu nối

Phần cứng giữ nguyên như đã lắp và đã dùng ở các bài trước. Bảng dưới ghi lại đúng cách nối hiện tại.

## Danh mục linh kiện

| # | Linh kiện | Số lượng | Ghi chú |
|---|---|---|---|
| 1 | Bo mạch ESP32 (CH340, cổng USB-C hoặc micro-USB) | 1 | chạy MicroPython 1.29 |
| 2 | Cảm biến siêu âm HC-SR04 | 1 | cảm biến 1: phát hiện cốc |
| 3 | Cảm biến nhiệt độ, độ ẩm DHT11 (module màu xanh) | 1 | cảm biến 2 |
| 4 | LED RGB cực âm chung | 1 | báo trạng thái |
| 5 | Điện trở 220 Ω | 3 | mỗi chân màu một điện trở |
| 6 | Còi buzzer thụ động | 1 | báo âm thanh |
| 7 | Module rơ-le 1 kênh (kích mức cao) | 1 | đóng ngắt nguồn máy bơm |
| 8 | Máy bơm nước chìm 5 V | 1 | cơ cấu chấp hành chính |
| 9 | Breadboard | 1 | |
| 10 | Dây nối (đực-đực, cái-đực) | nhiều | |
| 11 | Cáp USB cấp nguồn và nạp code | 1 | cấp 5 V từ máy tính |
| 12 | Hộp nhựa trong | 1 | cố định cảm biến siêu âm phía trên chỗ đặt cốc |

## Bảng đấu nối

| Linh kiện | Chân linh kiện | Chân ESP32 | Điện áp | Ghi chú |
|---|---|---|---|---|
| HC-SR04 | VCC | 5V (thanh nguồn 5 V) | 5 V | |
| HC-SR04 | Trig | GPIO18 | 3,3 V (tín hiệu) | |
| HC-SR04 | Echo | GPIO19 | tín hiệu ~5 V | xem mục "vấn đề còn tồn tại" trong README |
| HC-SR04 | GND | GND | 0 V | |
| DHT11 | DATA (chân S) | GPIO4 | 3,3 V | module xanh 3 chân |
| DHT11 | VCC (+) | 3V3 | 3,3 V | |
| DHT11 | GND (−) | GND | 0 V | |
| LED RGB | Đỏ (qua 220 Ω) | GPIO16 | 3,3 V | |
| LED RGB | Xanh lá (qua 220 Ω) | GPIO17 | 3,3 V | |
| LED RGB | Xanh dương (qua 220 Ω) | GPIO5 | 3,3 V | |
| LED RGB | Cực âm chung | GND | 0 V | |
| Còi buzzer thụ động | I/O | GPIO25 | 3,3 V | mức nghỉ là HIGH; âm lượng chỉnh bằng độ rộng xung PWM |
| Còi buzzer thụ động | VCC | 3V3 | 3,3 V | |
| Rơ-le | IN | GPIO26 | 3,3 V (tín hiệu) | kích mức cao |
| Rơ-le | VCC | 5V | 5 V | |
| Rơ-le | GND | GND | 0 V | |
| Máy bơm | dây đỏ | cực NO của rơ-le | 5 V | |
| Máy bơm | dây đen | GND | 0 V | |
| Rơ-le | COM | thanh nguồn 5 V | 5 V | |

## An toàn

- Thanh 3V3 và thanh 5V **không bao giờ được nối với nhau**.
- Khi không có nước, dây COM của rơ-le được rút ra, máy bơm không có điện; chỉ nghe tiếng "tách" của rơ-le và nhìn đèn chỉ thị để biết nó đã đóng.
- Chỉ bật bơm khi có nước và có người đứng cạnh giám sát.
