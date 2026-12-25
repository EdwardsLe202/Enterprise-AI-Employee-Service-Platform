# Kiểm tra gói triển khai

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 26](../specs/07-implementation-plan.md#tuan-26) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Chính sách triển khai và bằng chứng từ chối gói sai.

**Cần có trước** · [Tự động kiểm thử trước phát hành](75-release-tests.md)

**Nơi triển khai dự kiến** · `deploy/policies/` · `.github/workflows/`

## Các bước thực hiện

- [ ] Gắn phiên bản ứng dụng với đúng image đã kiểm thử. Lưu danh sách cấu hình, mô hình và phiên bản dữ liệu tương thích.
- [ ] Ký gói bằng Cosign. Cấu hình Kyverno chỉ chấp nhận gói của nguồn đã chọn trong môi trường thử.
- [ ] So gói đúng, gói chưa ký và gói sai nguồn. Ghi quyết định của cụm và vị trí phiên bản tốt gần nhất.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng một gói hợp lệ và một gói chưa ký hoặc sai chữ ký. Chỉ gói hợp lệ được chạy trong môi trường thử.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Diễn tập quay lui khi có tải](77-release-rollback.md)
