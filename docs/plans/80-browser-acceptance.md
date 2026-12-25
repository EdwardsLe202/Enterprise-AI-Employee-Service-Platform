# Chạy lại các luồng từ trình duyệt

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 27](../specs/07-implementation-plan.md#tuan-27) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Bảng kết quả 14 tình huống API và 10 tình huống dữ liệu.

**Cần có trước** · [Thử thời điểm và thứ tự bất thường](79-concurrency-tests.md)

**Nơi triển khai dự kiến** · `tests/e2e/` · `docs/reports/`

## Các bước thực hiện

- [ ] Kiểm tra lại [giao diện dùng chung](README.md#giao-dien) trên điện thoại và máy tính. Thử bàn phím, đổi người dùng, mất phiên, dữ liệu rỗng, lỗi API và nguồn bị thu hồi.
- [ ] Chuẩn bị phiên riêng cho An, Bình, HR, quản lý, IT và Security. Khôi phục dữ liệu giả trước mỗi kịch bản.
- [ ] Đi từ thao tác giao diện đến phản hồi API và bản ghi thực. Thử cả lúc dịch vụ AI tắt và người dùng vừa mất quyền.
- [ ] Đối chiếu từng ca trong hai đặc tả, lưu bằng chứng đã lọc và lỗi còn mở. Không đánh dấu đạt cho phần chưa chạy.

Theo dõi đủ 14 tình huống API và 10 tình huống cơ sở dữ liệu. Một kịch bản có thể cung cấp bằng chứng cho cả hai danh sách.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** mỗi lỗi đã sửa có kết quả trước và sau cùng một phép thử tự động để phát hiện nếu lỗi quay lại.

**Đối chiếu** · [Kiểm thử dữ liệu](../specs/05-database-design.md#kiem-thu) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Chọn một vấn đề có ảnh hưởng lớn](81-improvement-priority.md)
