# Viết README bằng các lệnh đã chạy thật

[Giai đoạn 8 · Nghiệm thu, đánh giá và bàn giao](README.md#ban-giao) · [Tuần 30](../specs/07-implementation-plan.md#tuan-30) · Dự kiến 6 giờ

**Sản phẩm cần bàn giao** · README gốc đã kiểm chứng và quy trình xử lý sự cố.

**Cần có trước** · [Khóa phiên bản sẽ đánh giá](83-release-freeze.md)

**Nơi triển khai dự kiến** · `README.md` · `scripts/` · `docs/runbooks/`

## Các bước thực hiện

- [ ] Kiểm tra hướng dẫn cho ba cấu hình gồm dịch vụ cơ bản, bổ sung worker và RAG, rồi các thí nghiệm dữ liệu và học máy. Ghi rõ lệnh nào chạy từ gốc và lệnh nào chạy trong portal.
- [ ] Tổng hợp lệnh cài đặt, cấu hình, tạo bảng, nạp dữ liệu, thử ứng dụng, phục hồi và dừng. Tách dịch vụ tùy chọn.
- [ ] Dùng một bản sao sạch, làm theo từng bước mà không dựa vào tệp riêng trên máy phát triển. Kiểm tra đường dẫn tương đối.
- [ ] Sửa README và hướng dẫn vận hành ở nơi phát hiện bước thiếu. Chạy lại sau khi sửa và ghi môi trường đã thử.

## Điều kiện hoàn thành

- [ ] **Kiểm tra** bằng bản sao Git sạch. Chỉ làm theo README từ đầu đến cuối. Sửa hướng dẫn nếu phải tự đoán thêm bước hoặc cần tệp chỉ có trên máy phát triển.

**Đối chiếu** · [Minh chứng đồ án](../specs/02-prd.md#cham-diem) · [Nghiệm thu API](../specs/06-api-specification.md#kiem-thu) · [Cấu trúc dự án](../specs/08-project-structure.md)

**Tiếp theo** · [Tập hợp minh chứng](88-evidence-index.md)
