# Kết quả khởi tạo dự án

**25/12/2026** · [Kế hoạch 00](../plans/00-project-bootstrap.md) · [Cách chạy](../../README.md) · [Thử sự cố](../runbooks/local-development.md)

## Môi trường

Đã kiểm tra trên macOS ARM64, Git 2.54.0, Docker Desktop dùng Engine 29.6.1
và Compose 5.3.0. Container chạy Node.js 24.24.0, Next.js 16.5.3,
Python 3.12.16, FastAPI 0.168.5, PostgreSQL 16.16 và Mailpit 1.29.7.

Đã dùng bản sao chỉ gồm tệp Git theo dõi và các tệp mới không bị bỏ qua,
tạo mật khẩu riêng và dùng dự án Compose thử trên cổng 13000, 18000,
18025. Không gắn mã nguồn hay môi trường thư viện từ máy vào container.
Đã dọn môi trường thử và chạy lại với các cổng mặc định.

## Kết quả quan sát

| Phép thử | Kết quả |
|---|---|
| Cấu hình | Compose từ chối mật khẩu rỗng và nêu tên `POSTGRES_PASSWORD`. Git bỏ qua `.env`, theo dõi được tệp mẫu và cả hai tệp khóa. |
| Dựng và kiểm tra | Bốn dịch vụ đạt `healthy`. `make check` qua các bước dựng web, kiểm tra kiểu, Ruff và 8 kiểm thử API. Các hook pre-commit đều qua. |
| Kiểm tra lỗi trong quy trình | Đổi kỳ vọng live thành `wrong` trong bản sao khiến 2 ca thất bại và Make trả lỗi. Khôi phục kỳ vọng rồi chạy lại thành công. |
| Đóng gói | API ở stage `release` nhập được `app.main` và không có pytest. Không thấy `api:8000`, `API_INTERNAL_URL` hay `POSTGRES_` trong tài nguyên web tĩnh. |
| Kết nối và thư | `make smoke` đọc được trang, API trực tiếp và qua web, giao diện Mailpit và đúng tiêu đề thư thử mới gửi qua SMTP nội bộ. |
| Trình duyệt | Đã mở Chrome ở độ rộng 360, 768 và 1440 px. Trang có đủ dấu tiếng Việt, không tràn ngang. |
| Dừng PostgreSQL | Live trả 200, ready trực tiếp và qua web trả 503. Bấm **Thử lại** thấy **Tạm gián đoạn**. Sau khi DB chạy lại, thử lại thành công mà không khởi động lại API. |
| Dừng API | Tải lại trang vẫn thấy **Mất kết nối**, ready qua web trả 502. Khởi động lại API rồi bấm **Thử lại** thấy trạng thái sẵn sàng. |
| Lưu dữ liệu | Đọc lại được dòng `31415` trong bảng thử sau `down` và `up --wait` cùng tên dự án. Đã xóa bảng thử. |

## Phần chưa xác minh

Đã chạy các bước của workflow trên máy cá nhân. Chưa chạy trên GitHub
Actions hoặc máy Linux x86-64. Các phép thử trình duyệt, dừng dịch vụ
và lưu dữ liệu được thực hiện riêng, chưa nằm trong CI. Trạng thái
sẵn sàng chỉ kiểm tra API và PostgreSQL. Thư được kiểm tra bằng smoke test.
