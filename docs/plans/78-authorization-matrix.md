# Kiểm tra phân quyền có hệ thống

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 27](../specs/07-implementation-plan.md#tuan-27) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Ma trận 1.200 tổ hợp và danh sách ca bổ sung ngoài ma trận.

**Cần có trước** · [Kiểm tra kết quả trước khi đóng](29-software-release.md) · [Chạy thử toàn bộ luồng hội thoại](65-chat-regression.md) · [Diễn tập quay lui khi có tải](77-release-rollback.md)

**Nơi triển khai dự kiến** · `tests/security/` · `fixtures/authorization/`

## Các bước thực hiện

- [ ] Định nghĩa từng giá trị của sáu chiều kiểm tra theo quyền trong PRD. Viết kết quả kỳ vọng độc lập với mã kiểm quyền đang chạy.
- [ ] Tạo các tổ hợp từ sáu chiều trên, gắn tình huống người xem và đối tượng. Đánh dấu có lý do các tổ hợp không thể xảy ra, không tính là đã qua.
- [ ] Gọi API và đối chiếu dữ liệu trả về, nhật ký và dữ liệu sau thao tác. Thử thêm quyền thay đổi giữa hai lần đọc.

Tạo 2 phạm vi công ty × 5 trạng thái tài khoản × 3 trường hợp văn phòng × 4 loại đối tượng × 5 đường truy cập × 2 thời điểm. Thử riêng Helpdesk tự duyệt và Security tự ghi đã cài.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** kết quả mong đợi ở API, giao diện và dữ liệu đã lưu. Bộ kiểm tra quyền độc lập với bộ 1.200 câu tiếng Việt. Một trường hợp đọc sai quyền cũng chặn phát hành.

**Đối chiếu** · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Thử thời điểm và thứ tự bất thường](79-concurrency-tests.md)
