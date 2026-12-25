# Chuẩn bị bộ một triệu sự kiện

[Giai đoạn 7 · Hạ tầng, thử tải và phục hồi](README.md#van-hanh) · [Tuần 24](../specs/07-implementation-plan.md#tuan-24) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Bảng quy mô thực và cấu hình tạo dữ liệu lớn.

**Cần có trước** · [Chạy thử với 100.000 sự kiện gốc](41-baseline-volume.md)

**Nơi triển khai dự kiến** · `fixtures/events/` · `tests/load/`

## Các bước thực hiện

- [ ] Ước lượng dung lượng đầu vào, vùng tạm và chỗ trống cần để chạy lại từ kết quả bộ nhỏ.
- [ ] Tạo cấu hình một triệu sự kiện với giờ cao điểm, giữ tỷ lệ và tham số có thể lặp lại. Tách riêng tệp tin phát lại.
- [ ] Kiểm tra số khóa, kích thước, phân bố và giới hạn tài nguyên. Ghi rõ nếu dừng ở bộ nhỏ.

Chỉ tăng từ 100.000 lên 1.000.000 sự kiện khi đã đối soát xong bộ nhỏ và còn đủ tài nguyên chạy lại một lần.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** số sự kiện gốc, số người và phiếu riêng biệt trước khi chạy. Không tính bản phát lại vào quy mô gốc.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Kiến trúc](../specs/04-system-architecture.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [So hai cỡ dữ liệu](70-batch-benchmark.md)
