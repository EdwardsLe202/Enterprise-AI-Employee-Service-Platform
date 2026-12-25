# Chia dữ liệu theo thời gian

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 15](../specs/07-implementation-plan.md#tuan-15) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · Ba tập có mốc chốt, số mẫu và kiểm tra rò rỉ dữ liệu.

**Cần có trước** · [Tính thời gian thực tế](42-response-labels.md)

**Nơi triển khai dự kiến** · `ml/datasets/splits/` · `ml/tests/`

## Các bước thực hiện

- [ ] Sắp phiếu theo giờ mở và chọn hai mốc chia theo thời gian. Không rải ngẫu nhiên phiên bản cùng một phiếu qua nhiều tập.
- [ ] Chỉ đưa vào tập học những phản hồi đã biết khi chốt tập đó. Giữ riêng khoảng cuối và hạn chế truy cập khi điều chỉnh.
- [ ] Ghi danh sách trường đầu vào và loại thông tin có sau lúc mở như giờ đóng, người xử lý cuối. Kiểm tra không trùng phiếu giữa các tập.

Chia gần 60% học, 20% điều chỉnh và 20% kiểm tra theo giờ mở phiếu. Lưu tỷ lệ thực tế nếu các phiếu cùng thời điểm cần nằm chung tập.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** với một phiếu mở trước ngày chốt nhưng trả lời sau ngày chốt. Không dùng phản hồi tương lai để huấn luyện.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tạo kết quả đối chứng theo nhóm](44-historical-quantiles.md)
