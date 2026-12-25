# Đối chiếu ít nhất 100 trường hợp

[Giai đoạn 5 · Dự báo phản hồi đầu tiên](README.md#du-bao) · [Tuần 16](../specs/07-implementation-plan.md#tuan-16) · Dự kiến 8 giờ

**Sản phẩm cần bàn giao** · Danh sách đối chiếu từng phiếu và kết luận có thể dùng hay chưa.

**Cần có trước** · [Chia dữ liệu theo thời gian](43-time-split.md) · [Chụp đầu vào ngay trước lúc mở phiếu](46-ticket-features.md)

**Nơi triển khai dự kiến** · `ml/evaluation/` · `tests/integration/` · `docs/reports/`

## Các bước thực hiện

- [ ] Chọn ít nhất 100 phiếu trải đều các nhóm, gồm dữ liệu trễ, mất kết nối và chuyển nhóm.
- [ ] Dựng lại số chờ từ lịch sử đã biết tại giờ đọc. Kiểm tra mốc đầy đủ không sau giờ sẵn sàng, giờ đọc và giờ mở phiếu.
- [ ] Ghép hai kết quả theo phiếu, tách sai lệch thứ tự, độ trễ và sai phạm vi. Chặn dữ liệu chưa giải thích khỏi bước huấn luyện.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** từng chênh lệch. Không đưa đầu vào biết sau khi mở phiếu vào tập học. Nếu chưa giải thích được sai lệch, giữ dự báo ở chế độ ẩn.

**Đối chiếu** · [Mục tiêu dự báo](../specs/02-prd.md#du-bao-thoi-gian-cho) · [Thiết kế dữ liệu](../specs/05-database-design.md) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tạo quy trình huấn luyện chạy lại được](48-training-pipeline.md)
