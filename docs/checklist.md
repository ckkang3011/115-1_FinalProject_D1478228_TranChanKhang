# Bảng kiểm tra tiêu chí (theo Final_project_vi.pdf)

Ký hiệu: ✅ đã xong và đã kiểm chứng · 🟡 đã làm nhưng cần bạn xác nhận/làm thêm · ⏳ chỉ bạn làm được · ❌ chưa làm.
Hạn nộp: **17:00 ngày 23/12/2026** (khuyến nghị nộp trước 22/12). Nộp trễ = 0 điểm.

## A. Ba sản phẩm bắt buộc (thiếu một = 0 điểm)

| Sản phẩm | Trạng thái | Ghi chú |
|---|---|---|
| Mã nguồn trên GitHub + bản zip dự phòng | 🟡 | Có repo git cục bộ (≥ 8 commit). ⏳ Bạn đăng nhập GitHub bằng tài khoản **của bạn**, tạo repo, đẩy lên. Zip tạo bằng `tools/make_zip.py` sau khi có video |
| Video 5–10 phút, `video/demo.mp4`, H.264 ≥ 1080p, giọng của bạn | ⏳ | Chỉ bạn quay được. Đặt file vào `video/demo.mp4`. Dưới 5 hoặc trên 10 phút trừ 3 điểm |
| Slide 10–20 trang (PDF + nguồn) | ✅ (nháp) | `slides/final_project.pdf` 14 trang + `final_project.md`. 🟡 Thay ảnh demo bằng ảnh phiên bản cuối, điền phần "SV điền" ở trang 12 |

## B. Cấu trúc thư mục nộp bài

| Mục | Trạng thái |
|---|---|
| `README.md` (8 mục) | ✅ |
| `slides/final_project.pdf` + `.md` | ✅ |
| `video/demo.mp4` | ⏳ |
| `src/main.py`, `pyproject.toml`, `uv.lock` | ✅ |
| `esp32/main.py`, `wifi_config.example.py` | ✅ |
| `node-red/flow.json` | ✅ (cần bạn nhập tài khoản broker khi import) |
| `docs/exploded_view.png`, `architecture.png`, `topics.md` | ✅ |

## C. Tiêu chí kỹ thuật bắt buộc

| Tiêu chí | Trạng thái | Nằm ở đâu / bằng chứng |
|---|---|---|
| GitHub ≥ 5 commit có ý nghĩa + `.gitignore` | 🟡 | `git log` (≥ 8 commit cục bộ); chưa đẩy lên GitHub |
| uv: `pyproject.toml` + `uv.lock` | ✅ | `uv sync` chạy được |
| CLI có `input()`, in có định dạng f-string (số thập phân) | ✅ | `src/main.py` (`ask_int`, `show_value` với `:.1f`) |
| Điều kiện theo ngưỡng + vòng lặp xử lý lô | ✅ | `check_alerts`, `do_listen` (vòng `for`) |
| list / dict | ✅ | `sensor_data.py`, `main.py` |
| ≥ 3 hàm tự viết có tham số, giá trị trả về, docstring | ✅ | nhiều hàm trong `src/` |
| ≥ 1 hàm đệ quy, nêu điều kiện dừng | ✅ | `flatten`, `connect_with_retry` (giải thích ở slide 7 và `docs/giai_thich_code_vi.md`) |
| ≥ 2 file `.py` có `if __name__ == "__main__":` | ✅ | `main.py` và các tệp test |
| Ghi csv/json với `with open` + try/except | ✅ | `src/storage.py` |
| ESP32 ≥ 1 cảm biến + ≥ 1 cơ cấu chấp hành | ✅ (code) · ⏳ chạy thật | HC-SR04, DHT11; rơ-le/bơm, LED, còi. Bản `main.py` mới **chưa chạy trên bo mạch thật** |
| MQTT publish + subscribe, bảng topic, giải thích QoS | ✅ | `docs/topics.md`, README mục 5, slide 6. Đã thử với máy chủ thật (nhóm B) |
| Node-RED `flow.json` import được, có ≥ 1 biểu đồ/đồng hồ | 🟡 | Có gauge và chart; đã thử trên Node-RED riêng của tôi với dữ liệu giả lập. ⏳ Bạn import vào Node-RED của bạn và thử với máy chủ thật |
| Bảng ca kiểm thử (T1/T2: đầu vào, mong đợi, thực tế, ✅) | 🟡 | `docs/test_cases.md`; nhóm E (bo mạch thật) **chưa chạy**, bạn chạy rồi điền |
| Không để lộ mật khẩu Wi-Fi/broker | ✅ | `.gitignore` + tệp `*.example.py`; cần rà soát lại trước khi đẩy lên GitHub |
| Giải thích được từng dòng code | ⏳ | Đọc `docs/giai_thich_code_vi.md` rồi tự nói lại |
| Khai báo AI ở slide cuối | 🟡 | Đã có; bạn điền các ô "SV điền" cho đúng sự thật |

## D. Điểm cộng (tối đa +5)

| Tiêu chí | Trạng thái |
|---|---|
| Điều khiển hai chiều | ✅ code + flow (3 nút lệnh); ⏳ thử với bo mạch thật |
| LWT / retained | ✅ code; đã thử với máy chủ thật (B5, B6); ⏳ thử với bo mạch thật |
| Thống kê dữ liệu dài hạn | ✅ `do_stats` → `summary.json` (cần có `log.csv` thật do bạn chạy nghe) |
| Nhiều thiết bị / wildcard | ❌ chưa làm (chỉ 1 thiết bị) |
| Kiểm thử tự động bằng `assert` | ✅ 6 + 13 ca |
| Thiết kế vỏ hộp | ❌ chưa làm (hiện dùng hộp nhựa có sẵn) |

## E. Việc chỉ bạn làm được (theo thứ tự)

1. Tạo `wifi_config.py` trên ESP32 từ tệp mẫu; chép `esp32/main.py` vào bo mạch (bấm STOP trước khi Save); bấm EN; xem dữ liệu lên topic.
2. Import `node-red/flow.json` vào Node-RED, nhập tài khoản broker trong tab Security, Deploy; thử 3 nút (bơm vẫn **không** chạy bằng lệnh MQTT).
3. Chạy nhóm E trong `docs/test_cases.md`, riêng ca có bơm thì làm khi có nước và có bạn giám sát; ghi kết quả thật.
4. Chạy `uv run src/main.py` (1 nghe và lưu, 2 thống kê) để có `data/log.csv` thật; chụp ảnh dashboard/bo mạch mới, thay vào slide.
5. Đăng nhập GitHub bằng tài khoản của bạn → tạo repo → đẩy mã (hiện máy đang đăng nhập bằng tài khoản khác, không phải của bạn).
6. Quay video 5–10 phút bằng giọng của bạn, lưu `video/demo.mp4`.
7. Điền khai báo AI cho đúng sự thật; đọc hiểu code; chạy `uv run tools/make_zip.py` rồi nộp trước 22/12.
