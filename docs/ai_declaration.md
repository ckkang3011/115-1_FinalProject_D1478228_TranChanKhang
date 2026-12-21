# Khai báo việc sử dụng AI

Công cụ AI đã dùng: **Claude** (Anthropic), chạy trong ứng dụng Claude Code trên máy tính của sinh viên.
Quy định của môn học cho phép dùng AI để tra cứu, gỡ lỗi và dựng bản nháp, với điều kiện khai báo cụ thể.

## AI đã làm gì

| Phần | AI đã dùng cho việc gì |
|---|---|
| `esp32/main.py` | Dựng bản nháp: tách chương trình rót nước đã chạy ở các bài trước thành các hàm có docstring, thêm subscribe lệnh, di chúc LWT, tin retain, xử lý khi mất Wi-Fi/broker |
| `src/*.py` | Dựng bản nháp các mô-đun `sensor_data`, `storage`, `mqtt_link`, `main` (menu), và các bài kiểm thử bằng `assert` |
| `node-red/flow.json` | Sửa flow đang chạy: đổi topic, thêm ô trạng thái online/offline và 3 nút lệnh |
| Gỡ lỗi kết nối | Viết và chạy các đoạn thử để tìm ra luật của máy chủ lớp: topic phải bắt đầu bằng tên thiết bị đang gửi (xem `docs/topics.md`) |
| `docs/`, `README.md`, slide | Dựng bản nháp tài liệu, hai hình vẽ (SVG), bảng kiểm tra tiêu chí |
| Giải thích code | Viết `docs/giai_thich_code_vi.md` để sinh viên học và tự trình bày |

## AI KHÔNG làm

- Lắp mạch, nối dây, bật nguồn, thử bơm nước: do sinh viên tự làm, AI không điều khiển phần cứng.
- Quay video và thuyết minh: do sinh viên tự làm bằng giọng của mình.
- Không tạo kết quả kiểm thử giả: các ca chưa chạy trên bo mạch thật được ghi rõ là "chưa chạy" trong `docs/test_cases.md`.
- Mật khẩu Wi-Fi và tài khoản MQTT không có trong kho GitHub; chỉ có tệp mẫu `*.example.py`.

## Sinh viên đã sửa và kiểm chứng những gì

Đã làm thật trong các buổi trước (với các phiên bản code tiền thân của đồ án này):

- Tự lắp toàn bộ mạch, xử lý các sự cố phần cứng (cắm nhầm chân làm mạch nóng, cáp USB yếu làm bo mạch bị rớt nguồn khi bơm chạy, đổi dây).
- Chạy thử trên bo mạch thật: ESP32 gửi dữ liệu lên MQTT và Node-RED hiển thị trên dashboard (có ảnh chụp).

Cần sinh viên điền trước khi nộp (sau khi tự đọc hiểu code và chạy thử bản mới trên bo mạch):

- [ ] Những dòng/chỗ sinh viên đã đọc kỹ, sửa hoặc đổi so với bản nháp của AI: ........................
- [ ] Những ca kiểm thử sinh viên đã tự chạy trên bo mạch thật (ghi vào `docs/test_cases.md`): ........................
- [ ] Sinh viên có thể giải thích từng dòng code khi nghiệm thu: ☐ có

Lưu ý: không dùng AI để viết phần tự bạch trong video; giọng nói trong video là giọng của sinh viên.
