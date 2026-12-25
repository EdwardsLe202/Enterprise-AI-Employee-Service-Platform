# Làm cách chọn giờ sớm nhất

[Giai đoạn 6 · Trợ lý AI và xếp lịch cả đợt](README.md#tro-ly) · [Tuần 21](../specs/07-implementation-plan.md#tuan-21) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Thuật toán đối chứng và đầu vào cố định dùng chung.

**Cần có trước** · [Ghi lịch trong một giao dịch](20-booking-confirmation.md) · [Đổi và hủy lịch](21-booking-changes.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/bookings/allocation/` · `fixtures/allocation/`

## Các bước thực hiện

- [ ] Tạo bộ dữ liệu riêng cho An, Bình và Chi với ba khung 09:00, 10:00 và 11:00. Giữ nguyên thứ tự người và nguồn lực.
- [ ] Tính trước suất hợp lệ theo đúng hàm kiểm tra đặt máy. Trừ lịch đã giữ và loại máy không còn sẵn sàng.
- [ ] Duyệt từng người, chọn khung sớm nhất, ghi lý do chưa xếp và phút chờ. Không ghi vào bảng lịch đã xác nhận.

An rảnh 09:00 hoặc 10:00. Bình chỉ rảnh 09:00. Chi rảnh 10:00 hoặc 11:00. Mỗi khung có một suất, các giờ đã loại lịch bắt buộc.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với [bộ thử ba người](../specs/02-prd.md#xep-lich-ca-dot), tách riêng khỏi lịch đón ở tuần 1. Cách chọn lần lượt xếp được 2 trong 3 người dù còn suất 11:00.

**Đối chiếu** · [Ràng buộc xếp lịch](../specs/02-prd.md#xep-lich-ca-dot) · [Kiến trúc](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Dùng OR-Tools để xét đồng thời](61-optimized-allocation.md)
