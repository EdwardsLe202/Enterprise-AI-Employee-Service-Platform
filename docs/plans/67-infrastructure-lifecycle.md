# Tự động dựng và gỡ môi trường

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 23](../specs/07-implementation-plan.md#tuan-23) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Cấu hình hạ tầng cùng hướng dẫn dựng, sửa lệch và dọn môi trường.

**Cần có trước** · [Đóng gói từng dịch vụ](66-service-packaging.md)

**Nơi triển khai dự kiến** · `infra/terraform/` · `infra/ansible/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Liệt kê tài nguyên, môi trường thử, trần chi phí và thời điểm gỡ. Nếu chưa có ngân sách, chỉ kiểm tra phần cục bộ.
- [ ] Dùng Terraform quản lý tài nguyên, Ansible cấu hình máy cần thiết. So thay đổi dự kiến với tài nguyên thuộc đúng môi trường.
- [ ] Diễn tập phát hiện cấu hình lệch và khôi phục. Viết quy trình gỡ có bước kiểm tra phạm vi và kiểm kê sau khi gỡ.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** trên môi trường thử riêng. Thay một thông số, phát hiện sai lệch, sửa rồi chạy lại để xác nhận không còn thay đổi ngoài dự kiến.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Khôi phục mô hình đã chọn](68-model-restore.md)
