# Kiểm tra môi trường cục bộ

Bắt đầu theo [README](../../README.md#chạy-trên-máy-cá-nhân). Chạy lệnh
từ thư mục gốc, dùng cùng tệp `.env` và cùng tên dự án Compose.

## Nếu không khởi động được

1. Chạy `docker version` và `docker compose version`. Mở Docker Desktop
   nếu chưa thấy phiên bản Server. Kiểm tra `docker compose up --help`
   có tùy chọn `--wait`.
2. Chạy `docker compose config --quiet`. Nếu thiếu `POSTGRES_PASSWORD`,
   điền giá trị trong `.env`. Khi đã có volume, dùng lại thông tin đăng nhập
   lúc tạo volume. Đổi biến môi trường không tự cập nhật tài khoản đã tạo.
3. Nếu gặp lỗi chiếm cổng, đổi cổng phía máy cá nhân theo README.
   Chạy `make up`, sau đó xem `docker compose ps` và
   `docker compose logs --tail=50 api portal db mailpit`. Chỉ chia sẻ
   nhật ký đã lọc, không gửi tệp cấu hình hay mật khẩu.

## Thử gián đoạn trong dự án riêng

Dùng một shell mới và chọn ba cổng trống. Giữ shell này cho đến khi
kết thúc để các lệnh dừng dịch vụ chỉ tác động lên dự án thử.

```sh
export COMPOSE_PROJECT_NAME="hr-probe-$$"
export WEB_PORT=13000 API_PORT=18000 MAIL_UI_PORT=18025
make up
make smoke
docker compose stop db
curl -i http://127.0.0.1:18000/health/live
curl -i http://127.0.0.1:18000/health/ready
curl -i http://127.0.0.1:13000/health/ready
```

Mở [web thử](http://127.0.0.1:13000) và bấm **Thử lại** sau từng thao tác.

| Thao tác | Kết quả mong đợi |
|---|---|
| Dừng DB như trên | Live trả 200, cả hai đường ready trả 503. Trang báo **Tạm gián đoạn**. |
| `docker compose start --wait db` | Trang báo **Hệ thống sẵn sàng** mà không cần khởi động lại API. |
| `docker compose stop api` rồi tải lại trang | Web vẫn mở được, ready qua web trả 502, trang báo **Mất kết nối**. |
| `docker compose start --wait api` | Thử lại thành công. Cả hai đường ready trả 200. |

Nếu mất thư, xem cổng thực tế bằng `docker compose port mailpit 8025`.
Đối chiếu tiêu đề do `make smoke` in ra. Phép thử chỉ gửi tới
`mailpit:1025` trong mạng Compose.

## Kiểm tra lưu dữ liệu

Trong dự án thử mới, dùng cấu hình người dùng và tên DB mặc định.

```sh
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U app_local -d employee_service \
  -c 'CREATE TABLE bootstrap_probe (id integer PRIMARY KEY); INSERT INTO bootstrap_probe VALUES (31415)'
make down
docker compose up --wait
docker compose exec -T db psql -At -U app_local -d employee_service -c 'SELECT id FROM bootstrap_probe'
docker compose exec -T db psql -U app_local -d employee_service -c 'DROP TABLE bootstrap_probe'
make down
```

Kết quả đọc lại phải là `31415`. Lệnh dừng giữ volume. Đóng shell thử
để các lần chạy tiếp theo dùng lại cổng và tên dự án thường ngày.
