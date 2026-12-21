# Giải thích code để học và tự trình bày

Khi nghiệm thu, giảng viên có thể chỉ vào một dòng bất kỳ và hỏi "dòng này làm gì". Tài liệu này giúp bạn trả lời.
Cách học: đọc từng mục, mở file tương ứng, đọc code với tài liệu bên cạnh, rồi tự nói lại bằng lời của mình.

## Bức tranh chung (nhớ phần này trước)

1. **ESP32** đo (siêu âm, DHT11), điều khiển (LED, còi, rơ-le → bơm), rồi **gửi** một tin JSON lên MQTT.
2. **MQTT broker** là "bưu điện": ESP32 gửi vào một topic, ai đăng ký topic đó thì nhận.
3. **Node-RED** đăng ký topic, tách số ra và vẽ lên dashboard. Nút trên dashboard gửi lệnh ngược về.
4. **Chương trình máy tính** (`src/`) cũng nhận tin, lưu ra file csv, tính thống kê, và gửi lệnh.

---

## Phần 1. `esp32/main.py` (chạy trên bo mạch)

**Đầu file.** `import` các thư viện. `import wifi_config as cfg` lấy mật khẩu từ file riêng để không đưa mật khẩu lên GitHub.
`STUDENT_ID`, `TOPIC_...`: tên topic. Máy chủ lớp chỉ nhận tin nếu topic bắt đầu bằng đúng tên thiết bị.

**Chân linh kiện.** `Pin(16, Pin.OUT)` là chân xuất tín hiệu; `Pin(19, Pin.IN)` là chân nhận tín hiệu.
`relay = Pin(26, Pin.OUT, value=0)` nghĩa là ngay khi khởi động rơ-le ở mức 0, tức **bơm tắt**.

| Hàm | Làm gì | Ý chính để nói |
|---|---|---|
| `color(r, g, b)` | bật/tắt 3 màu LED (1 = sáng) | tím = khởi động, xanh lá = chờ, xanh dương = rót, đỏ = cốc bị lấy |
| `beep(notes)` | phát danh sách nốt nhạc | thoát ngay nếu `muted` là True; `duty=VOLUME` chỉnh âm lượng |
| `measure_distance()` | đo khoảng cách bằng siêu âm | đo 3 lần, lấy số ở giữa (trung vị) để bớt nhiễu; không có tiếng vọng thì trả `None` |
| `read_dht()` | đọc nhiệt độ, độ ẩm | tối đa mỗi 2,5 giây; lỗi thì ghi `None`, không làm sập |
| `connect_wifi()` | nối Wi-Fi, đợi tối đa 20 giây | trả True/False |
| `on_command(topic, message)` | chạy khi có lệnh tới | chỉ có `mute`, `unmute`, `led_test`; **không có lệnh bật bơm** (an toàn) |
| `connect_mqtt()` | nối broker, đặt di chúc, đăng ký lệnh | di chúc LWT: nếu ESP32 biến mất, broker tự gửi `offline` |
| `check_commands()` | xem có lệnh mới không | `client.check_msg()`; nối lại khi lỗi |
| `send_data(status, distance)` | gửi một tin JSON | mất mạng thì bỏ qua lần gửi, **không dừng việc rót nước** |
| `calibrate()` | đo khoảng cách lúc không có cốc | 8 lần, lấy trung vị làm mốc `base` |
| `wait_for_cup(base)` | chờ cốc | cốc = khoảng cách gần hơn mốc 3 cm, **4 lần liên tiếp** (để không bị nhiễu đánh lừa) |
| `pour(base, distance)` | rót nước | bật rơ-le, rót tối đa `POUR_SECONDS` giây, lấy cốc đi thì dừng ngay; cuối cùng **luôn** `relay.value(0)` |
| `wait_cup_removed(base)` | chờ lấy cốc ra | tránh rót liên tục khi cốc vẫn còn đó |
| `main()` | vòng lặp chính | chờ cốc → rót → chờ lấy cốc ra → lặp lại |

Cuối file: `if __name__ == "__main__":` rồi `try ... finally`. Dù có lỗi gì, `finally` đảm bảo bơm tắt và đèn tắt.

**Câu hỏi hay gặp**
- *Vì sao đo 3 lần lấy trung vị?* Một lần đo có thể sai do nhiễu; lấy số ở giữa loại được giá trị lạc.
- *Vì sao cần 4 lần liên tiếp?* Để một lần đo sai không làm bơm chạy nhầm.
- *Nếu Wi-Fi rớt thì sao?* Máy vẫn rót bình thường; `send_data` thử nối lại sau 15 giây.
- *QoS/retain chọn thế nào?* Xem `docs/topics.md`.

---

## Phần 2. `src/sensor_data.py` (các hàm thuần, dễ kiểm thử)

| Hàm | Làm gì | Ví dụ |
|---|---|---|
| `parse_message(text)` | biến chuỗi JSON thành dict; hỏng hoặc thiếu khoá thì `None` | `try/except` bắt `ValueError` |
| `clean_number(value, low, high)` | chỉ nhận số trong khoảng cho phép, còn lại là `None` | nhiệt độ 500 → `None` |
| `make_record(data, time_text)` | tạo 1 bản ghi phẳng để lưu csv | dict gồm `time, status, cups, distance, temp, hum` |
| `check_alerts(record)` | trả **danh sách** cảnh báo | dùng `if` so với ngưỡng `MAX_TEMP`, `MAX_HUM`, `MIN_DISTANCE` |
| `average(values)` | trung bình, bỏ qua `None` | danh sách rỗng → `None` |
| `summarize(records)` | thống kê: trung bình, lớn nhất, nhỏ nhất, số cốc | dùng list comprehension để lọc `None` |
| `flatten(data, prefix)` | **đệ quy**: làm phẳng dict lồng nhau | xem bên dưới |

**Đệ quy trong `flatten`.** Hàm tự gọi chính nó. *Điều kiện dừng:* khi giá trị không phải dict thì chỉ lưu lại, không gọi nữa.
Ví dụ `{"b": {"c": 2}}` → gặp `b` là dict → gọi lại `flatten({"c": 2}, "b_")` → trả `{"b_c": 2}`.
Vì sao hợp với đệ quy? JSON có thể lồng nhau sâu bao nhiêu tầng cũng được, mà ta không biết trước độ sâu.

---

## Phần 3. `src/storage.py` (file và ngoại lệ)

- `save_record`: mở file với `with open(path, "a")` (a = nối thêm vào cuối), `csv.DictWriter` ghi 1 dòng, tệp mới thì ghi tiêu đề trước.
  `try/except OSError`: nếu không ghi được thì in lỗi và trả `False`, **chương trình không sập**.
- `load_records`: đọc csv thành list các dict. Tệp chưa có thì trả danh sách rỗng. Dòng hỏng thì bỏ qua.
- `to_number`: đổi chữ sang số; chuỗi rỗng hoặc sai định dạng thì `None`.
- `save_summary`: ghi dict thống kê ra `summary.json` bằng `json.dump`.

---

## Phần 4. `src/mqtt_link.py` (MQTT phía máy tính)

- `make_client`: tạo client `paho-mqtt`, bật TLS (`tls_set()`), đặt tài khoản.
- `connect_with_retry`: **đệ quy thử nối lại**. Thất bại thì chờ rồi gọi lại chính nó với thời gian chờ gấp đôi
  (1 → 2 → 4 → 8 giây) và số lần còn lại giảm 1. *Điều kiện dừng:* nối được (trả True) hoặc `tries == 0` (trả False).
  Đây gọi là *retry backoff*: chờ lâu dần để không làm nghẽn máy chủ.
- `listen`: đăng ký topic data, gom tin vào list `messages` bằng hàm `on_message`, dừng khi đủ số tin hoặc quá 60 giây.
  `on_connect` đăng ký lại mỗi lần nối lại.
- `send_command`: gửi lệnh với QoS 1 rồi đợi xác nhận (`wait_for_publish`).

---

## Phần 5. `src/main.py` (menu dòng lệnh)

- `ask_int(question, low, high)`: hỏi số nguyên, nhập sai thì hỏi lại (vòng `while True`, `try/except ValueError`).
- `show_value`: in số với **1 chữ số thập phân** bằng f-string `{value:.1f}`; `None` thì in "no data".
- `do_listen`: nghe → với mỗi tin (vòng `for`) kiểm tra → tạo bản ghi → in cảnh báo → lưu csv.
- `do_stats`: đọc csv → `summarize` → in thống kê → lưu `summary.json`.
- `do_command`: chọn lệnh trong danh sách → gửi.
- `main`: in menu lặp lại; `try/except Exception` quanh mỗi lựa chọn để menu **không bao giờ sập**.
- Dòng cuối `if __name__ == "__main__": main()`: chạy menu khi chạy trực tiếp file này, không chạy khi file khác `import` nó.

Vì sao tách nhiều file? `sensor_data` không đụng mạng hay file nên dễ kiểm thử; `storage` lo file; `mqtt_link` lo mạng; `main` lo giao diện. Mỗi file một việc.

---

## Phần 6. Kiểm thử tự động (`src/test_logic.py`, `src/test_esp32_logic.py`)

`assert điều_kiện` nghĩa là "tôi khẳng định điều kiện này đúng"; sai thì chương trình dừng và báo lỗi.
`test_esp32_logic.py` thay `Pin`, `network`, `umqtt` bằng đồ giả để chạy logic của `esp32/main.py` ngay trên máy tính.
**Nhớ nói đúng:** đây không phải kiểm thử trên bo mạch thật.

---

## Phần 7. Node-RED flow

`mqtt in` (nhận, tự nhận dạng JSON) → `JSON` → 4 ô `function` (mỗi ô lấy một trường: `p.distance`, `p.cups`, `p.temp`, `p.hum`)
→ `gauge` và `chart`. Ô `status (LWT)` → `ui-text` hiện `online`/`offline`. Ba nút `ui-button` → `mqtt out` gửi lệnh QoS 1.
Client ID của Node-RED là `D1478228-nr` để topic lệnh bắt đầu bằng `D1478228-nr/` đúng luật máy chủ.

---

## Chuẩn bị trả lời 5 câu hỏi nghiệm thu

1. *Em giải quyết vấn đề gì?* → user story trong README.
2. *Dữ liệu đi qua những đâu?* → cảm biến → ESP32 → Wi-Fi → broker → Node-RED → trình duyệt.
3. *Hàm nào đệ quy, dừng khi nào?* → `connect_with_retry` (dừng khi nối được hoặc hết lượt), `flatten` (dừng khi giá trị không phải dict).
4. *Cảm biến hỏng thì sao?* → `None` đi xuyên suốt, không có chỗ nào sập (xem bảng sự cố trong `docs/topics.md`).
5. *Em chứng minh nó chạy thật thế nào?* → video có bo mạch thật và dashboard; bảng `docs/test_cases.md` chỉ ghi kết quả thật.
