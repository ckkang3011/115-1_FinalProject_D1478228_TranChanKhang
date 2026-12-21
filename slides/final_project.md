# Máy rót nước thông minh không chạm

**ESP32 + MQTT + Node-RED**

Đồ án cuối kỳ · Lập trình Cơ bản (I) · 115-1

- Sinh viên: **Trần Chấn Khang (陳振康)**
- MSSV: **D1478228**
- Lớp / môn: 基礎程式設計(一) 1151 · GV 周永振
- Ngày: tháng 12 năm 2026

---

# 1. Tình huống và điểm khó chịu

- Máy lọc nước dùng chung có vòi và nút bấm: **mỗi người đều chạm tay** vào cùng một chỗ.
- Tay ướt, tay bẩn hoặc đang cầm đồ thì rất bất tiện.
- Hiện nay: bấm nút để mở, bấm lại để tắt. **Quên tắt thì nước tràn.**
- Không ai biết từ xa máy có đang hoạt động không, hôm nay đã rót bao nhiêu cốc.

Chưa đủ vì: chỉ có thao tác bằng tay, không tự dừng, không có thông tin về máy.

---

# 2. User story và yêu cầu chức năng

> Là một **người dùng máy lọc nước cần giữ tay sạch**, tôi muốn **đặt cốc xuống là nước tự chảy và tự dừng,
> đồng thời xem từ xa số cốc và máy còn hoạt động không**, bởi vì **chạm vào vòi hoặc nút dùng chung vừa mất vệ sinh vừa dễ làm nước tràn**.

| MVP (làm lần này) | Hướng phát triển (để sau) |
|---|---|
| Phát hiện cốc bằng siêu âm, tự rót 3 giây, tự dừng | Dừng theo mực nước thật (cảm biến mực nước / cân) |
| Dừng ngay nếu cốc bị lấy đi giữa chừng | Báo hết nước trong bình |
| Dashboard: khoảng cách, số cốc, nhiệt độ, độ ẩm | Biểu đồ số cốc theo ngày |
| Trạng thái online/offline, nút tắt tiếng / thử đèn | Điều khiển nhiều máy cùng lúc |

Lý do giới hạn MVP: cảm biến đặt phía trên chỉ thấy miệng cốc, không thấy mực nước.

---

# 3. Sơ đồ kiến trúc hệ thống

![](../docs/architecture.png)

Đo → gửi → nhận → hiển thị; lệnh đi ngược lại từ dashboard về ESP32.

---

# 4. Bản vẽ tách rời thiết bị

![](../docs/exploded_view.png)

---

# 5. Linh kiện và bảng đấu nối

| Linh kiện | Chân ESP32 | Điện áp |
|---|---|---|
| ESP32 DevKit | – | USB 5 V |
| HC-SR04 siêu âm (Trig / Echo) | GPIO18 / GPIO19 | 5 V |
| DHT11 (DATA) | GPIO4 | 3,3 V |
| LED RGB + 3 điện trở 220 Ω (R / G / B) | GPIO16 / 17 / 5 | 3,3 V |
| Còi buzzer thụ động | GPIO25 | 3,3 V |
| Rơ-le (IN) → máy bơm 5 V | GPIO26 | 5 V |

![](img/mach1.jpg)

Bảng đầy đủ (kèm chân linh kiện): `docs/wiring.md`. Thanh 3V3 và 5V không bao giờ nối với nhau.

---

# 6. Quy hoạch mạng và truyền thông

Wi-Fi → broker `mqtt.clearsky.idv.tw` cổng 8883 (TLS). **Luật của máy chủ:** topic phải bắt đầu bằng tên thiết bị đang gửi.

| Topic | Chiều | QoS | Retain |
|---|---|---|---|
| `D1478228/aita/esp32/water/data` | ESP32 → broker | 0 | Không |
| `D1478228/aita/esp32/water/status` | ESP32 → broker | 1 | **Có** (LWT `offline`) |
| `D1478228-nr/aita/esp32/water/cmd` | Node-RED → ESP32 | 1 | Không |
| `D1478228-pc/aita/esp32/water/cmd` | PC → ESP32 | 1 | Không |

- **data QoS 0:** số đo gửi liên tục, mất 1 tin thì 5 giây sau có tin mới.
- **status QoS 1 + retain:** người vào sau vẫn thấy ngay máy online hay offline.
- **cmd không retain:** nếu giữ, mỗi lần ESP32 khởi động lại sẽ nhận lại lệnh cũ.
- **Mất kết nối:** máy chủ tự phát `offline` (LWT); Wi-Fi rớt thì máy **vẫn rót nước**, thử nối lại sau 15 giây.

---

# 7. Kiến trúc chương trình

| Tệp | Việc của nó |
|---|---|
| `esp32/main.py` | đo, rót nước, gửi MQTT, nhận lệnh (hàm: `measure_distance`, `pour`, `send_data`, `on_command`...) |
| `src/sensor_data.py` | kiểm tra tin nhắn, cảnh báo, thống kê, **đệ quy** `flatten` |
| `src/storage.py` | ghi/đọc csv, ghi json, bắt lỗi file |
| `src/mqtt_link.py` | MQTT phía máy tính, **đệ quy** `connect_with_retry` |
| `src/main.py` | menu: nghe và lưu / thống kê / gửi lệnh |

**Đệ quy 1 – `connect_with_retry`:** nối thất bại thì chờ 1, 2, 4, 8 giây rồi gọi lại chính nó. Dừng khi nối được hoặc hết 5 lượt.

**Đệ quy 2 – `flatten`:** làm phẳng JSON lồng nhau; dừng khi giá trị không phải dict. Hợp với đệ quy vì không biết trước JSON lồng sâu mấy tầng.

---

# 8. Ảnh chụp demo: Node-RED flow và dashboard

![](img/flow.jpg)

*Ảnh chụp ngày 18/12 với phiên bản trước (cùng phần cứng, topic khác). Ảnh của phiên bản cuối sẽ thay thế khi chạy xong.*

---

# 8. Dashboard (tiếp)

![](img/dash1.jpg)

*Đồng hồ khoảng cách và số cốc, đường khoảng cách theo thời gian (ngày 18/12, phiên bản trước).*

---

# 9. Bảng ca kiểm thử

| Số | Loại | Tình huống | Kết quả |
|---|---|---|---|
| A1–A6 | tự động | tin hỏng, cảm biến `null`, ngưỡng, thống kê, đệ quy, csv | 6/6 đạt ✅ |
| B1–B6 | máy chủ thật | topic sai bị chặn; topic đúng QoS 0/1 nhận được; retain; LWT `offline` | 6/6 đạt ✅ |
| C1–C3 | dashboard (dữ liệu giả lập) | 4 đồng hồ, trạng thái, 3 nút lệnh | 3/3 đạt ✅ |
| D1–D7 | logic ESP32, phần cứng giả | broker hỏng, DHT lỗi, cốc bị lấy đi, mất kết nối; rơ-le luôn tắt | 13/13 đạt ✅ |
| E1–E7 | **bo mạch thật** | đặt cốc, lấy cốc giữa chừng, rút DHT, tắt Wi-Fi, nút Mute, rút nguồn, rót có nước | **chưa chạy** ⏳ |

Chi tiết từng ca: `docs/test_cases.md`. Nhóm E sẽ được ghi bằng kết quả thật khi chạy trên bo mạch.

---

# 10. Vấn đề gặp phải và cách giải quyết

| Bẫy đã mắc | Nguyên nhân | Cách giải quyết |
|---|---|---|
| ESP32 báo "đã gửi" nhưng dashboard trống | máy chủ lớp **bỏ lặng lẽ** tin nếu topic không bắt đầu bằng tên thiết bị | thử từng kiểu topic và client ID bằng script, đặt lại quy hoạch topic |
| Cắm sai chân, mạch rất nóng | cắm nhầm vị trí | rút ngay, chụp ảnh mạch từ trên xuống rồi nối lại từng bước |
| Bo mạch rớt nguồn khi bơm chạy | cáp USB yếu, thiếu dòng | đổi cáp tốt hơn |
| Còi kêu quá to | còi thụ động chạy ở độ rộng xung lớn | tăng `duty` PWM (`VOLUME`), rút ngắn nốt |
| LED không sáng đúng màu | cắm ngược chân LED RGB | đổi chiều, nối cực chung về GND |
| Lần đọc DHT đầu báo lỗi ETIMEDOUT | cảm biến cần thời gian sau khi khởi động | bắt lỗi, gửi `null`, lần sau đọc lại (không làm sập) |
| Node-RED hiện flow cũ | trình duyệt chưa tải lại; Deploy từ trang cũ sẽ ghi đè | luôn F5 trước khi Deploy |
| Thông báo lỗi bị lỗi mã hoá | đường dẫn có chữ có dấu | chỉ in tên tệp |

---

# 11. Kết luận và hướng phát triển

- Làm được một chuỗi hoàn chỉnh: **đo → gửi → nhận → hiển thị → điều khiển ngược**, có xử lý sự cố ở từng khâu.
- Điều học được: một hệ thống chạy thật khó ở chỗ **xử lý khi có điều bất thường** (mất mạng, cảm biến hỏng, luật máy chủ), không chỉ ở chỗ nối dây.
- Hướng phát triển: rót theo mực nước thật, báo hết nước, thống kê theo ngày, thêm cầu chia áp cho chân Echo của HC-SR04, vỏ hộp 3D.

---

# 12. Tài liệu tham khảo và khai báo việc sử dụng AI

**Tài liệu tham khảo:** slide các tuần của môn học (MQTT, Node-RED Dashboard 2.0); tài liệu `umqtt.simple` (MicroPython), `paho-mqtt` 2.x, `uv`.

**Khai báo sử dụng AI – công cụ: Claude (Anthropic), trong Claude Code.**

- **Dùng cho:** dựng bản nháp `esp32/main.py`, `src/*.py`, kiểm thử bằng `assert`, sửa flow Node-RED, tài liệu và hình vẽ; viết và chạy các đoạn thử để tìm ra luật của máy chủ.
- **Không dùng cho:** lắp mạch, nối dây, bật bơm, quay video và thuyết minh (làm tay và bằng giọng của chính mình).
- **Bản thân đã làm và kiểm chứng:** tự lắp và sửa lỗi phần cứng, chạy thử các phiên bản trước trên bo mạch thật. **[SV điền: những chỗ đã đọc, sửa, đổi so với bản nháp của AI; các ca nhóm E đã tự chạy]**
- Chi tiết: `docs/ai_declaration.md`.
