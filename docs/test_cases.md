# Bảng ca kiểm thử

Quy ước: **Loại** cho biết kiểm thử chạy ở đâu. Chỉ ca loại "bo mạch thật" mới chứng minh thiết bị chạy.
Cột "Kết quả thực tế" chỉ ghi những gì đã chạy thật; ca chưa chạy ghi "chưa chạy".

## A. Kiểm thử tự động trên máy tính (`uv run src/test_logic.py`, 6 ca)

| Số | Loại | Đầu vào / tình huống | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| A1 | tự động | tin nhắn hỏng, thiếu khoá, không phải dict, `None` | `parse_message` trả `None` | giống nhau | ✅ |
| A2 | tự động | cảm biến DHT gửi `null` | bản ghi có `temp=None`; có cảnh báo "DHT sensor read failed" | giống nhau | ✅ |
| A3 | tự động | nhiệt độ 40 °C, độ ẩm 90 % | cảnh báo nóng và ẩm; giá trị bình thường thì không cảnh báo | giống nhau | ✅ |
| A4 | tự động | danh sách rỗng / có `None` | `average` trả `None`; `summarize` bỏ qua `None` | giống nhau | ✅ |
| A5 | tự động | dict lồng nhau | `flatten` (đệ quy) cho `{"a_b": 1}` | giống nhau | ✅ |
| A6 | tự động | ghi rồi đọc csv; tệp không tồn tại; thư mục không tồn tại | đọc đúng; trả danh sách rỗng; không sập | giống nhau | ✅ |

Các giá trị trong nhóm này là số gõ tay để thử hàm, không phải số đo từ thiết bị.

## B. Kiểm thử với máy chủ MQTT thật (chạy từ máy tính ngày 21/12, không dùng bo mạch)

| Số | Loại | Tình huống | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| B1 | máy chủ thật | gửi vào topic `D1478228/aita/water/...` (sai dạng) | bị chặn | không nhận lại được tin nào | ✅ (hiểu luật) |
| B2 | máy chủ thật | gửi vào `D1478228/aita/esp32/...`, QoS 0 và QoS 1 | nhận lại được | nhận lại được cả hai | ✅ |
| B3 | máy chủ thật | client ID `D1478228-pc` gửi vào topic bắt đầu bằng `D1478228/` | bị chặn | không nhận lại được | ✅ (hiểu luật) |
| B4 | máy chủ thật | client ID `D1478228-pc` / `D1478228-nr` gửi vào topic bắt đầu bằng chính tên đó | nhận lại được | nhận lại được cả hai | ✅ |
| B5 | máy chủ thật | tin `online` có retain, người nghe vào sau | vẫn nhận được `online` (cờ retain) | nhận được | ✅ |
| B6 | máy chủ thật | cắt kết nối đột ngột, thiết bị có di chúc (LWT) | máy chủ tự gửi `offline` | nhận được `offline` | ✅ |

## C. Dashboard Node-RED (bản Node-RED riêng của mình, dữ liệu giả lập bằng ô inject, không có máy chủ)

| Số | Loại | Tình huống | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| C1 | mô phỏng | đưa vào JSON: distance 12,3; cups 3; temp 26; hum 61 | 4 đồng hồ hiện đúng 4 số | hiện 12.3, 3, 26, 61 | ✅ |
| C2 | mô phỏng | tin `online` ở topic status | ô "Device" hiện `online` | hiện `online` | ✅ |
| C3 | mô phỏng | bấm 3 nút Mute, Unmute, LED test | ra lệnh `mute`, `unmute`, `led_test` | đúng 3 lệnh, không lỗi | ✅ |

## D. Logic của `esp32/main.py` với phần cứng giả (`uv run src/test_esp32_logic.py`, 13 ca)

| Số | Loại | Tình huống | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| D1 | mô phỏng | broker không kết nối được | không sập, `client` là `None` | giống nhau | ✅ |
| D2 | mô phỏng | kết nối thành công | subscribe 2 topic lệnh; LWT `offline` retain QoS 1; gửi `online` retain | giống nhau | ✅ |
| D3 | mô phỏng | DHT lỗi | JSON đủ 6 khoá, `temp` là `null` | giống nhau | ✅ |
| D4 | mô phỏng | lệnh `mute`, `unmute`, lệnh lạ | đổi cờ im lặng; lệnh lạ không làm bơm chạy | giống nhau | ✅ |
| D5 | mô phỏng | cốc bị lấy đi lúc đang rót | dừng sớm, không tính cốc, rơ-le cuối cùng ở trạng thái TẮT | giống nhau | ✅ |
| D6 | mô phỏng | rót xong bình thường | `cups` +1, rơ-le cuối cùng TẮT | giống nhau | ✅ |
| D7 | mô phỏng | mất kết nối khi đang gửi | không sập, `client` là `None` | giống nhau | ✅ |

## E. Thiết bị thật (sinh viên chạy và ghi kết quả; AI không điền thay)

| Số | Loại | Đầu vào / tình huống | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| E1 | bo mạch thật | đặt cốc dưới cảm biến | LED xanh dương, rơ-le kêu "tách" 3 giây, dashboard `pouring` rồi `done`, số cốc tăng 1 | chưa chạy | ⏳ |
| E2 | bo mạch thật | lấy cốc đi giữa chừng | dừng ngay, LED đỏ, `cup removed`, không tăng số cốc | chưa chạy | ⏳ |
| E3 | bo mạch thật | rút cảm biến DHT | in "DHT error", dữ liệu `temp`/`hum` là `null`, máy vẫn rót nước | chưa chạy | ⏳ |
| E4 | bo mạch thật | tắt điểm phát sóng Wi-Fi rồi bật lại | máy vẫn rót khi mất Wi-Fi; tự gửi lại khi có Wi-Fi | chưa chạy | ⏳ |
| E5 | bo mạch thật | bấm nút Mute trên dashboard rồi để máy rót | còi im lặng; Unmute thì còi kêu lại | chưa chạy | ⏳ |
| E6 | bo mạch thật | rút nguồn ESP32 | dashboard hiện `offline` (LWT) | chưa chạy | ⏳ |
| E7 | bo mạch thật | rót có nước (có người giám sát) | nước chảy khoảng 3 giây rồi dừng | chưa chạy | ⏳ |

## Lịch sử: phiên bản trước của đồ án trên bo mạch thật

Đây là kết quả thật của phiên bản tiền thân (cùng phần cứng, topic và code khác) trong bài Node-RED ngày 18/12; **không thay cho nhóm E**:
ESP32 gửi dữ liệu lên máy chủ của lớp, Node-RED nhận và dashboard hiện distance, cups, temperature, humidity (có ảnh chụp màn hình).
