# Quy hoạch MQTT topic

Máy chủ (broker): `mqtt.clearsky.idv.tw`, cổng **8883** (TLS), tài khoản do giảng viên cấp.

## Luật của máy chủ (đã kiểm chứng bằng thực nghiệm)

Máy chủ của lớp **chỉ nhận tin gửi lên khi phần đầu của topic trùng với tên thiết bị (client ID) đang gửi**,
và topic phải có dạng `<client ID>/aita/esp32/...`. Tin sai luật bị bỏ **lặng lẽ**: chương trình vẫn
báo "đã gửi" nhưng không ai nhận được. Vì vậy mỗi thiết bị gửi tin có một client ID riêng và
topic của nó bắt đầu bằng đúng client ID đó. Việc nghe (subscribe) thì không bị giới hạn như vậy.

| Ai gửi | Client ID | Topic được phép bắt đầu bằng |
|---|---|---|
| ESP32 | `D1478228` | `D1478228/aita/esp32/` |
| Node-RED | `D1478228-nr` | `D1478228-nr/aita/esp32/` |
| Chương trình máy tính (`src/main.py`) | `D1478228-pc` | `D1478228-pc/aita/esp32/` |

## Bảng topic

| Topic | Chiều | Ví dụ payload | QoS | Retain | Mô tả |
|---|---|---|---|---|---|
| `D1478228/aita/esp32/water/data` | ESP32 → broker | `{"sid":"D1478228","status":"ready","cups":1,"distance":14.6,"temp":25,"hum":59}` | 0 | Không | Gửi mỗi 5 giây khi chờ và mỗi khi đổi trạng thái |
| `D1478228/aita/esp32/water/status` | ESP32 → broker | `online` / `offline` | 1 | **Có** | `online` khi kết nối, `offline` do máy chủ tự gửi (LWT) khi ESP32 mất kết nối |
| `D1478228-nr/aita/esp32/water/cmd` | Node-RED → ESP32 | `mute` / `unmute` / `led_test` | 1 | Không | Ba nút bấm trên dashboard |
| `D1478228-pc/aita/esp32/water/cmd` | PC → ESP32 | `mute` / `unmute` / `led_test` | 1 | Không | Menu số 3 của `src/main.py` |

Trường `status` trong `data`: `ready` (chờ cốc), `pouring` (đang rót), `done` (rót xong),
`cup removed` (cốc bị lấy đi giữa chừng), `remove cup` (đợi lấy cốc ra).
Giá trị `null` trong `temp`, `hum` hoặc `distance` nghĩa là cảm biến đọc thất bại.

## Vì sao chọn như vậy

- **`data` dùng QoS 0, không retain.** Dữ liệu đo gửi liên tục, mất một tin thì 5 giây sau có tin mới.
  Không cần giữ tin cũ, vì tin cũ sẽ làm người mới vào tưởng đó là số hiện tại.
- **`status` dùng QoS 1 và retain.** Đây là một trạng thái, không phải số đo. Người mở dashboard sau
  vẫn phải thấy ngay máy đang `online` hay `offline`, nên cần giữ tin cuối cùng. QoS 1 để chắc chắn tin tới nơi.
- **`cmd` dùng QoS 1, không retain.** Lệnh phải tới được ESP32 ít nhất một lần. Không retain vì nếu giữ
  lại, mỗi lần ESP32 khởi động lại sẽ nhận lại lệnh cũ (ví dụ `mute`) mà không ai vừa bấm.
- **Lệnh bơm nước không tồn tại.** Điều khiển từ xa chỉ gồm tắt/mở âm báo và thử đèn. Bơm chỉ chạy khi cảm biến thấy cốc,
  vì máy bơm là phần gây hại nếu bị điều khiển nhầm.

## Khi mất kết nối thì chuyện gì xảy ra

- **ESP32 mất kết nối đột ngột:** máy chủ tự phát `offline` (di chúc LWT, retain) vào topic `status`;
  dashboard hiện `offline`. Khi kết nối lại, ESP32 phát `online`.
- **Dashboard (Node-RED) mất kết nối:** Node-RED tự nối lại; nhờ `status` có retain nên nó biết ngay
  trạng thái hiện tại khi nối lại.
- **Lệnh bấm lúc ESP32 đang offline:** lệnh bị mất, vì ESP32 dùng phiên sạch (clean session) nên máy chủ không giữ
  lệnh để gửi sau. Người dùng thấy dashboard ghi `offline` và bấm lại khi máy `online`.

## Cách xử lý sự cố trong chương trình

| Sự cố | ESP32 (`esp32/main.py`) | Chương trình máy tính (`src/`) |
|---|---|---|
| Wi-Fi rớt | `send_data` phát hiện, nối lại Wi-Fi; máy vẫn rót nước bình thường | — |
| Không nối được broker | bắt lỗi, bỏ qua lần gửi, thử lại sau 15 giây (không làm đứng vòng rót nước) | `connect_with_retry` thử lại 5 lần, chờ 1, 2, 4, 8 giây (đệ quy) |
| Cảm biến DHT trả lỗi | giữ `temp`/`hum` là `None`, gửi `null`, in lỗi | `check_alerts` báo "DHT sensor read failed", `summarize` bỏ qua `None` |
| Cảm biến siêu âm không có tiếng vọng | `measure_distance` trả `None`, vòng lặp xử lý | `clean_number` biến thành `None` |
| Tin nhắn hỏng / thiếu khoá | — | `parse_message` trả `None`, bỏ qua tin đó |
| Không ghi được tệp | — | `storage` bắt `OSError`, in lỗi, chương trình chạy tiếp |
