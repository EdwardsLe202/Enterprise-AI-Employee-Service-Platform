# 0001 · Môi trường phát triển cục bộ

**Đã áp dụng ngày 25/12/2026** · [Kế hoạch khởi tạo](../plans/00-project-bootstrap.md)

## Đóng gói

Chọn Node.js 24 và npm cho Next.js, Python 3.12 và uv cho FastAPI,
PostgreSQL 16 cho dữ liệu và Mailpit cho thư thử. Cả nhóm có thể chạy
cùng quy trình bằng Compose. Tệp khóa cố định phiên bản thư viện. Các
image nền theo dòng phiên bản để nhận bản vá khi tải lại, nên phiên bản
vá có thể khác [lần kiểm tra](../reports/project-bootstrap.md).

Portal chỉ cần ngữ cảnh dựng trong `apps/portal`. API cần `uv.lock` ở
gốc và cấu hình của từng thành viên workspace. Dockerfile chọn rõ tệp
cần chép. Compose và CI dùng stage `test` có Ruff, pytest và mã kiểm thử.
Stage mặc định `release` chỉ lấy môi trường chạy đã cài gói API.

## Kiểm tra kết nối

Trình duyệt chỉ gọi `/health/ready` cùng tên miền. Next.js đọc
`API_INTERNAL_URL` khi nhận yêu cầu, kiểm tra phản hồi rồi chỉ trả mã
trạng thái và giá trị cho phép. Cách này giữ tên máy Compose ở phía
máy chủ và cho phép thay địa chỉ API khi chạy cùng image.

Trang web có kiểm tra sức khỏe riêng để vẫn mở được khi API dừng.
API đợi PostgreSQL sẵn sàng khi khởi động. Mỗi lần kiểm tra dữ liệu mở
một kết nối ngắn, chạy `SELECT 1` rồi đóng kết nối. Cách này có chi phí
mở kết nối nhưng cho phép thử lại ngay sau khi PostgreSQL phục hồi.
Giới hạn chờ tăng từ 2 giây ở API lên 4 giây ở Next.js và 6 giây ở
trình duyệt để lớp bên trong có thời gian trả lỗi.
