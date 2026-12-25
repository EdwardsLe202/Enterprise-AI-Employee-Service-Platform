# Tạo bộ sinh hoạt động giả

[Giai đoạn 4 · Dữ liệu và báo cáo](README.md#du-lieu) · [Tuần 11](../specs/07-implementation-plan.md#tuan-11) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Lệnh tạo lại dữ liệu và bảng tổng kiểm tra.

**Cần có trước** · [Kiểm tra kết quả trước khi đóng](29-software-release.md)

**Nơi triển khai dự kiến** · `fixtures/events/` · `tests/integration/`

## Các bước thực hiện

- [ ] Tạo chương trình sinh dữ liệu trong `fixtures/events/`, nhận số người, văn phòng, tỷ lệ từng hoạt động và giá trị khởi tạo ngẫu nhiên.
- [ ] Sinh theo trình tự hợp lệ từ mở đến phản hồi, chuyển hoặc hủy. Tách luồng phát lại, tin trễ và lỗi cố ý khỏi tập gốc.
- [ ] Xuất bảng kết quả mong đợi theo từng công ty, nhóm và ngày. Gắn nhãn mô phỏng và kiểm tra không có nội dung nhân viên thật.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách chạy hai lần với cùng tham số. Số người, số phiếu và kết quả từng công ty khớp nhau giữa hai lần chạy. Không đếm một lượt xem trang thành một nhân viên mới.

**Đối chiếu** · [Cách đếm số chờ](../specs/02-prd.md#bao-cao) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chuẩn hóa sự kiện](31-event-contract.md)
