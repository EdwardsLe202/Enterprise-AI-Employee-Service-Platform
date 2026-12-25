# Tự động kiểm thử trước phát hành

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 26](../specs/07-implementation-plan.md#tuan-26) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Quy trình kiểm thử tự động và ví dụ lần phát hành bị chặn.

**Cần có trước** · [Kiểm tra kết quả trước khi đóng](29-software-release.md) · [Kiểm tra hành động ngoài quyền](59-agent-permissions.md) · [Đóng gói từng dịch vụ](66-service-packaging.md)

**Nơi triển khai dự kiến** · `.github/workflows/` · `scripts/check.sh` · `tests/`

## Các bước thực hiện

- [ ] Mở rộng `.github/workflows/ci.yml` có từ [tuần đầu](00-project-bootstrap.md). Giữ kiểm tra nhanh cho mỗi lần đề xuất thay đổi. Chạy thêm kiểm thử tích hợp và phục hồi trước khi phát hành.
- [ ] Thêm bước dựng môi trường sạch để kiểm tra phối hợp API, dữ liệu và giao diện trong GitHub Actions.
- [ ] Chạy riêng ca sát hạn, yêu cầu đồng thời và quyền bị thu hồi. Dùng lịch giả lập để kết quả ổn định.
- [ ] Kiểm tra nâng cấp bảng và khả năng bản cũ đọc dữ liệu mới. Chặn bước triển khai nếu bất kỳ kiểm tra bắt buộc nào lỗi.

Thử giới hạn 5, 6, 7 lần gọi, thời hạn 15 giây và ngay trước, đúng, sau 168 giờ phê duyệt. Một lỗi vượt quyền phải chặn bản phát hành.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng cách đưa một lỗi có chủ đích vào nhánh thử. Quy trình phải dừng trước khi phát hành và chỉ rõ tình huống thất bại.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Kiểm tra gói triển khai](76-artifact-verification.md)
