# enterprise-hr-ai-platform
An enterprise-grade Vietnamese HR AI platform integrating real-time data engineering, MLOps, agentic RAG, LLMOps, and intelligent onboarding optimization.

[Tổng quan bằng tiếng Việt](docs/specs/01-project-brief.md) · [Kế hoạch triển khai](docs/plans/README.md) · [Cấu trúc dự án](docs/specs/08-project-structure.md) · [Giao diện](docs/plans/README.md#giao-dien)

Trước khi bắt đầu một kế hoạch hoặc tính năng, xem [quy ước tạo nhánh, review và merge](CONTRIBUTING.md).

## Chạy trên máy cá nhân

Cần Git, Docker đang chạy, Docker Compose có `up --wait`, Make, curl và shell
POSIX. Các lệnh dưới đây chạy ở thư mục gốc. Image đã chạy với Node.js
24.24.0, Python 3.12.16, PostgreSQL 16.16 và Mailpit 1.29.7 trên Docker
29.6.1, Compose 5.3.0. Không cần cài Node.js hay Python trên máy để dùng Make.

### Lần đầu

Tạo cấu hình một lần. Điền mật khẩu riêng cho `POSTGRES_PASSWORD` trong
`.env` trước khi chạy Docker. Có thể tạo chuỗi ngẫu nhiên bằng
`openssl rand -hex 24`. Giữ nguyên mật khẩu khi mở lại cùng volume.

```sh
test -f .env || cp .env.example .env
```

Sau khi lưu cấu hình, chạy các lệnh sau.

```sh
docker compose config --quiet
make up
docker compose ps
make smoke
```

| Địa chỉ mặc định | Kết quả |
|---|---|
| [Cổng nhân viên](http://localhost:3000) | Trạng thái, giờ kiểm tra và nút **Thử lại** |
| [API trực tiếp](http://localhost:8000/health/live) | `{"status":"ok"}` khi tiến trình đang chạy |
| [API sẵn sàng](http://localhost:8000/health/ready) · [Qua web](http://localhost:3000/health/ready) | `{"status":"ready"}` sau khi truy vấn PostgreSQL thành công |
| [Hộp thư Mailpit](http://localhost:8025) | Thư có tiêu đề bắt đầu bằng `bootstrap-` sau mỗi lần chạy smoke test |

Nếu cổng đã bận, đổi `WEB_PORT`, `API_PORT` hoặc `MAIL_UI_PORT` trong
`.env`, rồi chạy lại `make up`. Địa chỉ nội bộ giữ nguyên. Smoke test tự
tìm các cổng đã công bố. PostgreSQL và SMTP chỉ dùng trong mạng Compose.

### Kiểm tra và mở lại

```sh
make check
docker compose logs --tail=50 api portal db mailpit
make down
docker compose up --wait
make smoke
```

`make check` dựng image từ hai tệp khóa, kiểm tra kiểu TypeScript, dựng
Next.js, chạy Ruff và pytest. `make down` giữ volume PostgreSQL. Khi sửa mã,
dùng `make up` để dựng lại image. Hộp thư thử được tạo lại khi xóa container.

Có thể chạy thêm `uvx pre-commit run --all-files` trên máy có uv và Git.
Để chạy hook khi commit, dùng `uvx pre-commit install`.

[Xử lý sự cố](docs/runbooks/local-development.md) · [Quyết định kỹ thuật](docs/adr/0001-local-bootstrap.md) · [Kết quả kiểm tra](docs/reports/project-bootstrap.md)
