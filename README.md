# Máy rót nước thông minh không chạm (ESP32 + MQTT + Node-RED)

**Sinh viên:** D1478228 – Trần Chấn Khang (陳振康) · Trường Đại học Phùng Giáp · Môn Lập trình Cơ bản (I) 115-1, giảng viên 周永振

Đặt cốc dưới cảm biến siêu âm, máy tự bơm nước vài giây rồi dừng, không cần chạm tay vào nút nào.
ESP32 gửi số cốc, nhiệt độ, độ ẩm lên MQTT; Node-RED hiển thị trên dashboard và gửi lệnh ngược về.

## 1. Tình huống cần giải quyết (user story)

> Là một **người dùng máy lọc nước cần giữ tay sạch (tay ướt, tay bẩn hoặc đang bận)**, tôi muốn
> **đặt cốc xuống là nước tự chảy và tự dừng, đồng thời xem từ xa máy đã rót bao nhiêu cốc và máy còn hoạt động không**,
> bởi vì **chạm tay vào vòi hoặc nút bấm dùng chung vừa mất vệ sinh vừa dễ làm nước tràn khi quên tắt**.

(MVP: tự rót khi có cốc, tự dừng khi cốc bị lấy đi, báo trạng thái và số cốc lên dashboard.
Để lại cho sau: dừng theo mực nước thật, báo hết nước, lịch sử theo ngày. Lý do: cảm biến siêu âm đặt phía trên chỉ thấy miệng cốc, không thấy mực nước.)

## 2. Cấu trúc thư mục

```
README.md            thuyết minh đồ án (file này)
slides/              slide PDF + tệp gốc
video/demo.mp4       video giới thiệu (nộp kèm trong tệp nén)
src/                 chương trình Python phía máy tính (uv)
esp32/               chương trình MicroPython trên bo mạch
node-red/flow.json   flow xuất từ Node-RED
docs/                bản vẽ tách rời, sơ đồ kiến trúc, quy hoạch topic, bảng đấu nối, giải thích code
```

## 3. Danh mục linh kiện (BOM) và bảng đấu nối

Xem đầy đủ trong [docs/wiring.md](docs/wiring.md). Tóm tắt:

| Linh kiện | Chân ESP32 | Điện áp |
|---|---|---|
| HC-SR04 (Trig / Echo) | GPIO18 / GPIO19 | 5 V |
| DHT11 (DATA) | GPIO4 | 3,3 V |
| LED RGB đỏ / xanh lá / xanh dương (220 Ω) | GPIO16 / GPIO17 / GPIO5 | 3,3 V |
| Còi buzzer thụ động | GPIO25 | 3,3 V |
| Rơ-le (IN) → máy bơm 5 V | GPIO26 | 5 V |

## 4. Sơ đồ kiến trúc và bản vẽ tách rời

![Hình 4-1 Sơ đồ kiến trúc](docs/architecture.png)

![Hình 3-1 Bản vẽ tách rời](docs/exploded_view.png)

Luồng dữ liệu: **HC-SR04, DHT11 (đo) → ESP32 (gửi) → Wi-Fi → MQTT broker → Node-RED (nhận, hiển thị) → trình duyệt**;
lệnh đi ngược lại: **nút trên dashboard → broker → ESP32 (hành động)**.

## 5. Bảng quy hoạch MQTT topic

| Topic | Chiều | Payload | QoS | Retain |
|---|---|---|---|---|
| `D1478228/aita/esp32/water/data` | ESP32 → broker | JSON `sid, status, cups, distance, temp, hum` | 0 | Không |
| `D1478228/aita/esp32/water/status` | ESP32 → broker | `online` / `offline` (LWT) | 1 | Có |
| `D1478228-nr/aita/esp32/water/cmd` | Node-RED → ESP32 | `mute` / `unmute` / `led_test` | 1 | Không |
| `D1478228-pc/aita/esp32/water/cmd` | PC → ESP32 | `mute` / `unmute` / `led_test` | 1 | Không |

Lý do chọn QoS/retain, cách xử lý mất kết nối và luật của máy chủ (topic phải bắt đầu bằng tên thiết bị): xem [docs/topics.md](docs/topics.md).

## 6. Cài đặt và chạy

Cần: [uv](https://docs.astral.sh/uv/), Thonny (nạp code cho ESP32), Node-RED có cài `@flowfuse/node-red-dashboard`.

**A. Chương trình máy tính**

```powershell
uv sync
copy src\pc_config.example.py src\pc_config.py     # rồi mở pc_config.py điền tài khoản MQTT thật
uv run src/test_logic.py                           # kiểm thử tự động (không cần phần cứng)
uv run src/test_esp32_logic.py                     # kiểm thử logic ESP32 bằng phần cứng giả
uv run src/main.py                                 # menu: 1 nghe và lưu, 2 thống kê, 3 gửi lệnh
```

**B. ESP32** (giữ nguyên phần cứng như bảng đấu nối)

1. Trong Thonny: sao chép `esp32/wifi_config.example.py` thành `wifi_config.py`, điền Wi-Fi và tài khoản MQTT, lưu vào bo mạch.
2. Lưu `esp32/main.py` vào bo mạch (Save as → MicroPython device → `main.py`).
3. Bấm nút EN để khởi động lại; chương trình tự chạy. Màu LED: tím = khởi động, xanh lá = chờ cốc, xanh dương = đang rót, đỏ = cốc bị lấy đi.

**C. Node-RED**

1. Menu → Import → chọn `node-red/flow.json` → Import.
2. Bấm đúp ô MQTT-in → cây bút cạnh server `clearsky_8883` → thẻ Security → nhập Username và Password của lớp → Update → Deploy.
3. Mở dashboard: `http://127.0.0.1:1880/dashboard/data`.

## 7. Vấn đề còn tồn tại và hướng phát triển

- **Rót theo thời gian, chưa theo mực nước.** Cảm biến siêu âm đặt phía trên chỉ thấy miệng cốc, nên mỗi cốc rót đúng 3 giây (`POUR_SECONDS`). Hướng phát triển: cảm biến mực nước hoặc cân.
- **Chân Echo của HC-SR04 phát tín hiệu khoảng 5 V nhưng chân GPIO của ESP32 là 3,3 V.** Mạch hiện tại vẫn đọc ổn định; cách an toàn hơn là thêm cầu chia áp. Phần cứng được giữ nguyên theo yêu cầu.
- **Máy bơm chưa được thử với nước đầy đủ** trong phiên làm việc này; việc này phải có người giám sát (xem phần kiểm thử).
- Lệnh bấm lúc ESP32 offline bị mất (phiên sạch); dashboard hiện `offline` để người dùng biết.
- Dữ liệu dài hạn mới chỉ có thống kê đơn giản (trung bình, lớn nhất, nhỏ nhất) từ `data/log.csv`, chưa vẽ biểu đồ theo ngày.

## 8. Tài liệu tham khảo và khai báo việc sử dụng AI

Tài liệu tham khảo: slide các tuần của môn học (MQTT, Node-RED Dashboard 2.0); tài liệu `umqtt.simple` của MicroPython; tài liệu `paho-mqtt` 2.x; tài liệu `uv`.

**Khai báo sử dụng AI:** xem [docs/ai_declaration.md](docs/ai_declaration.md) (nội dung giống trang slide cuối cùng).

Bảng ca kiểm thử và kết quả: [docs/test_cases.md](docs/test_cases.md). Giải thích từng phần code để trình bày: [docs/giai_thich_code_vi.md](docs/giai_thich_code_vi.md).
Bảng kiểm tra tiêu chí của đề: [docs/checklist.md](docs/checklist.md).
