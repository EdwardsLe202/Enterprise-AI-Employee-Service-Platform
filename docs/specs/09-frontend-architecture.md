# Kiến trúc giao diện · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

An mở thư mời trên điện thoại, xem lịch rồi hỏi cách nhận máy. IT mở cùng cổng trên máy tính để xác nhận bàn giao. Hai người dùng chung cách hiển thị trạng thái và biểu mẫu, còn menu và hành động phụ thuộc vào quyền hiện tại.

## Cấu trúc trong ứng dụng web

```text
apps/portal/
├── public/
├── src/
│   ├── app/
│   │   ├── layout.tsx             # Ngôn ngữ, kiểu chữ, cấu hình chung
│   │   ├── page.tsx               # Trang đầu lúc khởi tạo
│   │   ├── globals.css
│   │   ├── loading.tsx
│   │   ├── error.tsx
│   │   ├── (auth)/
│   │   │   ├── invitation/
│   │   │   └── login/
│   │   └── (workspace)/
│   │       ├── layout.tsx         # Điều hướng và vùng làm việc
│   │       ├── dashboard/
│   │       ├── chat/
│   │       ├── bookings/
│   │       ├── devices/
│   │       ├── tickets/
│   │       ├── leave/
│   │       ├── manager/
│   │       ├── hr/
│   │       ├── support/
│   │       ├── it/
│   │       ├── security/
│   │       └── reports/
│   ├── components/
│   │   ├── ui/                    # Nút, ô nhập, hộp thoại
│   │   ├── layouts/               # Khung trang, thanh đầu trang
│   │   ├── navigation/            # Menu theo quyền
│   │   └── shared/                # Thông báo lỗi, trạng thái trống
│   ├── features/                  # Mỗi nhóm nghiệp vụ một thư mục
│   ├── lib/                       # Gọi API, hiển thị ngày giờ
│   ├── providers/                 # Cấu hình phiên và bộ nhớ đệm
│   ├── hooks/                     # Hành vi dùng chung
│   └── types/                     # Kiểu dữ liệu dùng ở nhiều nơi
├── components.json
├── package.json
├── package-lock.json
└── Dockerfile
```

Nhóm `(auth)` và `(workspace)` giúp dùng bố cục khác nhau. Trang `src/app/(workspace)/chat/page.tsx` mở tại `/chat`. Dùng `/invitation` cho trang mở thư. Địa chỉ gọi máy chủ vẫn theo [đặc tả API](06-api-specification.md), ví dụ `/api/v1/chat/turns`.

## Khi viết một màn hình mới

1. Trang trong `app/` chọn bố cục, đọc tham số đường dẫn và gọi thành phần nghiệp vụ. Dùng thành phần chạy phía máy chủ cho nội dung ban đầu khi phù hợp. Phần cần tương tác như nhập mã, mở hộp thoại và gửi tin chạy ở trình duyệt.
2. Đặt biểu mẫu, thao tác, quy tắc hiển thị và kiểm thử riêng trong `features/`. Ví dụ `features/chat/components/` chứa ô nhập và thẻ nguồn. `features/chat/api/` gọi API qua `lib/api.ts`. Dùng `features/chat/hooks/` cho trạng thái lượt chat.
3. Nếu nhiều màn hình cùng cần một thành phần, đưa phần thật sự dùng chung vào `components/`. Ví dụ nút xác nhận dùng chung, quy tắc được phép hủy lịch vẫn ở `features/bookings/`.
4. Kiểm thử trạng thái đang tải, có dữ liệu, rỗng, phản hồi một phần, mất kết nối và hết quyền trước khi nối sang chức năng kế tiếp.

## Giao diện dùng chung

| Thành phần | Quyết định đề xuất | Cách kiểm tra |
|---|---|---|
| Màu, chữ và khoảng cách | Dùng biến CSS theo ý nghĩa như nền, chữ, lỗi, cảnh báo, thành công. Tailwind CSS dùng lại các biến này. | Chữ tiếng Việt đủ dấu. Trạng thái có nhãn hoặc biểu tượng bên cạnh màu. |
| Thư viện giao diện | Dùng shadcn/ui làm nền cho nút, ô nhập và hộp thoại. Chỉ thêm thành phần khi có màn hình sử dụng. | Đóng hộp thoại trả con trỏ về nút đã mở. Có thể thao tác bằng bàn phím. |
| Biểu mẫu | Với biểu mẫu nhiều trường, dùng React Hook Form và Zod để kiểm tra dữ liệu đầu vào. Giữ thông tin đã nhập khi máy chủ từ chối vì xung đột. | Báo đúng ô cần sửa, chỉ lưu sau khi người dùng xác nhận lại. |
| Dữ liệu máy chủ | Dùng TanStack Query khi cần làm mới, phân trang hoặc đồng bộ nhiều màn hình. Giới hạn bộ nhớ đệm theo phiên, xóa khi đổi tài khoản. | An đăng xuất rồi Bình đăng nhập trên cùng trình duyệt không thấy lịch hoặc phiếu của An. |
| Điện thoại và máy tính | Menu thu gọn trên màn hình hẹp. Thông tin chính, nút xác nhận và lỗi phải nhìn thấy mà không kéo ngang cả trang. | Thử ở 360, 768 và 1440 pixel, phóng to chữ và dùng bàn phím. |

## Menu hiển thị theo phiên

| Người dùng | Điểm vào chính | Giới hạn quan trọng |
|---|---|---|
| Người có thư mời | Lịch, việc cần làm, hỏi đáp. Mở thêm đặt máy và phiếu khi tới mốc 2. | Chưa xem số dư phép hoặc xin cài phần mềm. |
| Nhân viên đã kích hoạt | Thêm phép cá nhân và thiết bị của mình. | Chỉ chọn lần giao thiết bị còn hiệu lực khi xin cài. |
| Quản lý trực tiếp | Người đang phụ trách, lịch đón và việc tiếp nhận. | Quan hệ quản lý không cấp quyền xem phiếu riêng. |
| HR | Hồ sơ, lịch, tài liệu, phiếu và báo cáo được giao. | Chỉ truy cập trong phạm vi đang phụ trách. |
| IT Helpdesk | Kho máy, lịch giao, phiếu IT và cài đặt. | Phải có quyết định còn hiệu lực để bắt đầu cài. |
| Security | Hàng chờ xét duyệt và xác nhận khắc phục. | Không thay IT ghi nhận đã cài. |

**Dữ liệu cần cho menu.** Đề xuất bổ sung `capabilities` vào phản hồi `GET /me`, là danh sách quyền hiển thị tính từ phiên hiện tại. Giao diện chỉ dùng để chọn menu. Mọi lần mở đối tượng và ghi dữ liệu đều phải kiểm tra lại trên API. Xem [cách triển khai menu](../plans/ui/05-role-based-navigation.md).

## Ví dụ An hỏi lịch và cách nhận máy

- Khi gửi, giữ một bản câu hỏi trên màn hình và báo đang xử lý. Chống bấm gửi lặp trong lúc chờ.
- Khi có kết quả, ghép mỗi phần với đúng nguồn. Thời gian hiển thị theo múi giờ văn phòng. Khi API lịch lỗi, chỉ hiển thị hướng dẫn đã xác minh.
- Khi mở trích dẫn, lấy lại mục từ máy chủ. Nếu HR đã thu hồi tài liệu, gỡ nội dung cũ khỏi màn hình và thông báo cho An.
- Chỉ giữ lịch sử tạm trong phiên. Việc truyền câu trả lời từng phần hoặc lưu lịch sử lâu dài cần hợp đồng API riêng trước khi triển khai.

Xem [6 kế hoạch giao diện](../plans/README.md#giao-dien) để biết thời điểm triển khai và từng phép thử.
