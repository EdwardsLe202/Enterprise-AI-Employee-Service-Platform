# Đóng gói bản 160 giờ

[Giai đoạn 2 · Tài khoản, phiếu hỗ trợ và nhận máy](README.md#dich-vu) · [Tuần 8](../specs/07-implementation-plan.md#tuan-8) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bản chạy 160 giờ, video và kết quả đối chiếu ban đầu.

**Cần có trước** · [Đo chất lượng bản đầu tiên](11-first-demo.md) · [Hiển thị số ngày phép](14-leave-balance.md) · [Làm hàng chờ của HR và IT](17-support-queue.md) · [IT xác nhận bàn giao](22-device-handover.md)

**Nơi triển khai dự kiến** · `README.md` · `tests/smoke/` · `tests/e2e/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chạy lại `make check` và `make smoke` từ bản sao sạch. Kiểm tra gói AI được nạp trong cả API và worker, giao diện vẫn dùng được khi dịch vụ mô hình tắt.
- [ ] Dựng từ bản sao mới, chạy kiểm thử lịch, quyền, phiếu và bàn giao trên cơ sở dữ liệu thử. Bổ sung lệnh thiếu vào README.
- [ ] Đo bốn việc cơ bản khi bật và tắt dịch vụ phụ. Lưu thời gian, lỗi và số lần cần hỏi thêm. Lọc thông tin riêng khỏi Langfuse.
- [ ] Thử chuyển tài khoản sau khi có phiếu và lịch. Lưu phiên bản chạy cục bộ và ghi rõ chức năng phần mềm chưa bật.

Đo bốn việc gồm tìm giờ hẹn, tra giấy tờ, đặt máy và gửi phiếu. Lưu cùng một bộ đầu vào để so lại khi bảo vệ.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách tắt các dịch vụ AI và phân tích. Lịch, phiếu và bàn giao vẫn chạy. Kích hoạt tài khoản sau khi đã đặt máy và gửi phiếu vẫn giữ được cả hai.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tạo biểu mẫu xin cài DBeaver](24-software-request.md)
