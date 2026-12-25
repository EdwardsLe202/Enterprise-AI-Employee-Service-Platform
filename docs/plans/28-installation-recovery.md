# Xử lý thu hồi giữa lúc cài

[Giai đoạn 3 · Phê duyệt phần mềm](README.md#phe-duyet) · [Tuần 10](../specs/07-implementation-plan.md#tuan-10) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Hai luồng phục hồi với bằng chứng ai thực hiện từng bước.

**Cần có trước** · [Ghi từng lần IT cài](27-installation-attempts.md)

**Nơi triển khai dự kiến** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/security/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/`

## Các bước thực hiện

- [ ] Khi mất hiệu lực, ghi tạm dừng trước khi cho báo xong. IT kiểm tra trên đúng máy, lưu phần mềm đã có hay chưa.
- [ ] Nếu đã cài, trình lại đúng bản. Khi được duyệt lại, lưu quyết định lúc hoàn tất bên cạnh quyết định lúc bắt đầu.
- [ ] Khi bị từ chối, Security chỉ định hành động, IT ghi kết quả, Security xác nhận. Chặn sửa nội dung hoặc đóng phiếu để bỏ qua ngoại lệ.

Nếu đã cài nhưng bị từ chối duyệt lại, giữ nguyên `REJECTED`. Chỉ chuyển từ `REQUIRES_REMEDIATION` sang `RESOLVED` khi Security xác nhận.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** cả hai nhánh. Duyệt lại thì IT hoàn tất đúng lần cài cũ với quyết định mới. Từ chối thì giữ phiếu mở đến khi Security xác nhận đã khắc phục. Không cho đổi phiên bản để bỏ qua bước này.

**Đối chiếu** · [Phê duyệt và cài đặt](../specs/06-api-specification.md#phan-mem) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Tiếp theo** · [Kiểm tra kết quả trước khi đóng](29-software-release.md)
