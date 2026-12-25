# Chụp đầu vào ngay trước lúc mở phiếu

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 16](../specs/07-implementation-plan.md#tuan-16) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Dữ liệu đầu vào cố định của từng phiếu.

**Cần có trước** · [Cho gửi từ biểu mẫu](15-ticket-submission.md) · [Nối số chờ từ Flink qua Feast vào Redis](45-online-queue.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/tickets/` · `services/api/app/modules/predictions/` · `ml/features/online/` · `tests/integration/`

## Các bước thực hiện

- [ ] Module dự báo trong API chỉ đọc đầu vào đã công bố qua giao diện đã thống nhất. Không nhập mã huấn luyện vào dịch vụ tạo phiếu.
- [ ] Đọc số chờ với thời gian chờ có giới hạn ngay trước khi tạo phiếu. Chỉ lấy dữ liệu của đúng nhóm nhận ban đầu.
- [ ] Lưu `ticket_features` cùng phiếu, gồm thời điểm đọc, nguồn, số chờ, ca làm và tình trạng dữ liệu. Khi thiếu thì để trống giá trị.
- [ ] Thử gửi lại cùng khóa và chuyển nhóm. Không chụp lại đầu vào khác cho phiếu đã tạo.

Kiểm tra thứ tự từ mốc dữ liệu đầy đủ đến lúc sẵn sàng, lúc đọc rồi lúc mở phiếu. Không dùng bản cập nhật đến sau thời điểm đọc.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** khi nhóm có 3 phiếu. An làm hàng chờ tăng lên 4 nhưng đầu vào của An vẫn là 3. Chuyển nhóm sau đó không sửa đầu vào đã lưu.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Đối chiếu ít nhất 100 trường hợp](47-feature-audit.md)
