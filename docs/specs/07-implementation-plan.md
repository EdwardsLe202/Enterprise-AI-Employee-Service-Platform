# Kế hoạch triển khai · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

**Việc đầu tiên là giúp An mở thư mời và xem đúng lịch của mình.** Cuối tuần đầu, HR có thể gửi thư thử, An đăng nhập trên trình duyệt và thấy chị Hà đón mình lúc 09:00. Lấy được lịch đúng rồi mới nối trợ lý AI vào lịch đó.

[Mở 90 kế hoạch chính theo giai đoạn](../plans/README.md) · [Bắt đầu khởi tạo dự án](../plans/00-project-bootstrap.md) · [6 việc giao diện](../plans/README.md#giao-dien)

## Lộ trình cho một người thực hiện

Dự kiến **20 giờ mỗi tuần**, gồm khoảng 16 giờ xây chức năng và 4 giờ kiểm thử, sửa lỗi, lưu kết quả. Mỗi tuần có 3 việc có thể kiểm tra riêng. Ước tính ban đầu cho ba việc lần lượt là 6, 6 và 8 giờ, đã tính thời gian kiểm tra. Sau tuần đầu, dùng số giờ thực tế để điều chỉnh.

| Thời gian | Giờ làm thêm trong giai đoạn | Giờ lũy kế | Sản phẩm có thể trình diễn |
|---|---:|---:|---|
| [Tuần 1–4](#tra-cuu) | 80 | 80 | **Mốc 1.** An hỏi lịch, mở đúng nguồn và xem nháp phiếu. |
| [Tuần 5–8](#giao-dich) | 80 | 160 | Bản chạy thử trên máy cá nhân có tài khoản nhân viên, phiếu và lịch nhận máy. |
| [Tuần 9–10](#phan-mem) | 40 | 200 | **Mốc 2.** An xin cài DBeaver, IT và Security xử lý từ lúc gửi đến khi đóng phiếu. |
| [Tuần 11–14](#du-lieu) | 80 | 280 | Báo cáo số chờ và người thiếu lịch khớp dữ liệu gốc. |
| [Tuần 15–18](#du-bao) | 80 | 360 | Dự báo thời gian phản hồi. Khi tắt dự báo vẫn gửi được phiếu. |
| [Tuần 19–22](#tro-ly) | 80 | 440 | So sánh cách trả lời, giới hạn quyền trợ lý và xếp lịch cả đợt. |
| [Tuần 23–26](#van-hanh) | 80 | 520 | Chạy thử có tải, phát hiện sai nội dung và quay về bản hoạt động đúng. |
| [Tuần 27–30](#ban-giao) | 80 | 600 | **Mốc 3.** Đánh giá độc lập, dựng lại từ đầu và bàn giao đồ án. |

PLAN v4 dự kiến 28 tuần chính và tối đa 4 tuần dự phòng. Lịch này dùng 2 tuần dự phòng cho phần duyệt phần mềm bổ sung trong [yêu cầu sản phẩm](02-prd.md#cai-phan-mem). Vì vậy, các việc sau tuần 8 lùi 2 tuần. Còn 2 tuần dự phòng ngoài **600 giờ**. Đây là ước tính công sức, chưa gắn với hạn nộp cụ thể.

**Phân bổ phần giao diện.** Sáu kế hoạch UI chia nhỏ công việc của ba tuần đầu. Tuần 1 phác thảo hành trình, đặt màu và chữ, dựng thành phần cùng bố cục trước khi nối trang đăng nhập. Tuần 2 làm menu theo quyền và tuần 3 làm trang chat. Những việc này nằm trong thời gian của các kế hoạch chính. Kiểm tra lại ước tính sau tuần 1 và ghi riêng thời gian vượt dự kiến.

**Khi nào đánh dấu xong?** Chạy được chức năng, thử tình huống ghi dưới ô đó và lưu kết quả có thể kiểm tra lại. Nếu thay đổi dữ liệu, kiểm tra cả màn hình và bản ghi trong cơ sở dữ liệu. Một việc chưa chạy được thì giữ nguyên ô trống.

<a name="tra-cuu"></a>

## Tuần 1–4 · Mở thư mời và hỏi đáp có nguồn

Dùng [kiến trúc chạy trên máy cá nhân](04-system-architecture.md), một ứng dụng FastAPI chia theo chức năng và một giao diện Next.js. PostgreSQL giữ hồ sơ và lịch. Chỉ khởi động thêm công cụ tìm kiếm và mô hình khi đến tuần 3.

<a name="tuan-1"></a>

### Tuần 1 · An đăng nhập và xem lịch của mình

- [ ] **Dựng web, API và cơ sở dữ liệu.** Tạo `apps/portal` cho Next.js, `services/api` cho FastAPI, `tests` cho kiểm thử và `fixtures` cho dữ liệu giả. Dùng Docker Compose để chạy web, API, PostgreSQL và hộp thư thử. Thêm cấu hình mẫu, uv workspace ở gốc, kiểm tra tự động trên GitHub và hướng dẫn khởi động.
  - **Kiểm tra** bằng cách khởi động từ máy chưa có dữ liệu. Trang đầu báo kết nối được API. Khi dừng PostgreSQL, API báo chưa sẵn sàng và giao diện hiện thông báo dễ hiểu.
- [ ] **Tạo hồ sơ và lịch đón.** Viết tập lệnh tạo bảng công ty, văn phòng, phòng ban, nhân viên, quan hệ quản lý, vai trò, tài khoản, lịch và việc cần làm theo [thiết kế dữ liệu](05-database-design.md). Nạp An, Bình, chị Hà và tài khoản HR thử. Tạo hai văn phòng và một công ty thứ hai để thử cách ly. Trước tuần 5, dùng tài khoản nhân viên mô phỏng có sẵn trong môi trường thử cho HR và quản lý.
  - **Kiểm tra** bằng cách nạp lại hai lần. An vẫn chỉ có một hồ sơ, một quản lý và một lịch 09:00–09:30. Không thể gán người của công ty khác làm quản lý.
- [ ] **Mở thư mời và hiển thị lịch.** Tạo bảng thư mời, mã xác minh và phiên. Dựng [khung giao diện](../plans/ui/04-application-layout.md) rồi làm màn hình nhập mã, đăng xuất, gọi `GET /me` và `GET /me/schedule`. Dùng tài khoản HR thử để phát thư qua API vào hộp thư cục bộ. Tuần 2 mới cần giao diện quản trị. Tạo sớm bảng chống ghi trùng, nhật ký và hàng đợi sự kiện cho thao tác ghi.
  - **Kiểm tra** theo [luồng đăng nhập](06-api-specification.md#dang-nhap). An thấy 09:00, lễ tân tầng 1 và tên chị Hà. Dùng lại mã, dùng thư hết hạn, mở lịch Bình hoặc dùng phiên đã đăng xuất đều bị chặn.

**Gợi ý chia 5 buổi đầu tiên**

| Buổi | Dành 4 giờ để làm gì? | Trước khi dừng |
|---|---|---|
| 1 | Tạo thư mục, chạy trang Next.js và API, cấu hình Docker Compose. | Mở trình duyệt và nhìn thấy phản hồi từ FastAPI. |
| 2 | Kiểm tra PostgreSQL, thư thử, chạy kiểm thử tự động. Phác thảo hai màn hình đầu và bắt đầu tạo bảng. | Dừng rồi chạy lại dịch vụ. Xác nhận dữ liệu đã lưu vẫn còn. |
| 3 | Tạo hồ sơ và truy vấn lịch theo công ty. Chốt màu, kiểu chữ, ô nhập và nút dùng chung. | Kiểm tra lịch của An và Bình khác nhau. Ghi cách tạo lại dữ liệu thử. |
| 4 | Dựng bố cục đăng nhập và lịch. Phát thư, xác minh mã dùng một lần và tạo phiên. Cấu hình hạn dùng và giới hạn nhập sai cho môi trường thử. | Thử mã đúng, sai, đã dùng và hết hạn bằng đồng hồ giả lập. |
| 5 | Nối trang nhập mã với trang lịch. Thêm xử lý phiên hết hạn và kiểm thử từ trình duyệt. | Quay lại một lượt thành công và một lượt bị chặn. Ghi số giờ thực tế và việc còn thiếu. |

<a name="tuan-2"></a>

### Tuần 2 · HR cập nhật lịch, người phụ trách và hướng dẫn

- [ ] **Làm màn hình tiếp nhận cho HR.** Nối [menu theo quyền](../plans/ui/05-role-based-navigation.md). Cho phép tìm hoặc tạo hồ sơ, chọn văn phòng và quản lý, phát lại hoặc thu hồi thư, thêm lịch đón và buổi giới thiệu. Tạo đủ 30 thư thử. Dùng chung cách kiểm tra phiên bản và chống gửi trùng của [API](06-api-specification.md#quy-uoc).
  - **Kiểm tra** bằng cách mở lịch trên hai cửa sổ. HR đổi giờ ở cửa sổ đầu. Cửa sổ còn lại phải tải lại trước khi ghi đè. Cấp lại thư phải vô hiệu thư cũ.
- [ ] **Làm trang của quản lý trực tiếp.** Hiển thị người mới được giao, lịch và việc cần làm. Cho HR chuyển quản lý theo thời điểm hiệu lực. Chỉ người được giao mới hoàn thành công việc tương ứng.
  - **Kiểm tra** bằng cách chuyển An từ chị Hà sang quản lý mới. Chị Hà mất quyền ngay lần đọc tiếp theo. Không ai được tự đánh dấu đã bàn giao máy ở trang này.
- [ ] **Làm kho hướng dẫn của HR.** Chuẩn bị 20 tài liệu ngắn. Đặt loại tệp và dung lượng cho bản thử. Tạo biểu mẫu tải tệp, chọn nhóm đọc, văn phòng, ngày hiệu lực và số bản. Thêm màn hình duyệt, thay thế, thu hồi. Lưu tệp gốc riêng với từng mục dùng để trích dẫn.
  - **Kiểm tra** bằng cách nhập lại cùng bản hai lần. Chỉ một bản được áp dụng. Tệp khác nội dung nhưng cùng số bản phải bị từ chối. An chỉ thấy tài liệu đã duyệt cho đúng nhóm.

<a name="tuan-3"></a>

### Tuần 3 · Trợ lý tìm đúng mục trong hướng dẫn

- [ ] **Đưa tài liệu vào công cụ tìm kiếm.** Thêm `services/worker/`, `packages/ai/` và `packages/contracts/` vào workspace. Dựng API và worker từ gốc repo. Chia tệp theo tiêu đề và mục, giữ vị trí trong tệp gốc. Dùng BGE-M3 để biểu diễn ý nghĩa đoạn văn và lưu vào Qdrant. Ghi trạng thái từng mục để tiếp tục khi bị gián đoạn.
  - **Kiểm tra** bằng cách dừng giữa lần nhập rồi chạy lại. Mỗi mục xuất hiện đúng một lần và mở được đúng bản gốc.
- [ ] **Giới hạn tài liệu được tìm.** Lọc công ty, văn phòng, nhóm người đọc và ngày áp dụng trước khi tìm. Kiểm tra lại quyền trong PostgreSQL trước khi đưa đoạn cho mô hình, khi trả lời và khi mở liên kết.
  - **Kiểm tra** bằng cách thu hồi hướng dẫn khi Qdrant vẫn giữ bản cũ. Hỏi lại và mở liên kết cũ đều không thấy nội dung đã thu hồi.
- [ ] **Trả lời bằng tiếng Việt kèm nguồn.** Nối mô hình chạy qua llama.cpp với `POST /chat/turns`. Trả riêng từng phần câu trả lời và liên kết tới đúng mục. Nối [giao diện chat](../plans/ui/06-chat-interface.md) để mở nguồn bên cạnh câu trả lời.
  - **Kiểm tra** với câu “Chưa có email công ty thì em nhận máy ở đâu?”. Khi hai nguồn mâu thuẫn, trợ lý nói rõ phần chưa xác minh và gợi ý hỏi HR.

<a name="tuan-4"></a>

### Tuần 4 · Ghép lịch cá nhân với hướng dẫn chung

- [ ] **Tách câu hỏi thành từng ý.** Trước mắt dùng từ khóa. Với “Mai em đến lúc nào và nhận máy ở đâu?”, tính ngày theo văn phòng, lấy giờ từ API lịch và quy trình từ tài liệu. Giữ nguyên số liệu gốc.
  - **Kiểm tra** bằng cách đổi giờ từ 08:30 sang 09:00 giữa hai lượt hỏi. Khi tắt API lịch, câu trả lời chỉ còn phần hướng dẫn và lời báo chưa kiểm tra được giờ.
- [ ] **Soạn phiếu khi thiếu thông tin.** Làm `POST /ticket-drafts` và mẫu xem trước gồm nhóm nhận, tiêu đề và nội dung. Cho sửa, bỏ nháp hoặc trả lời câu hỏi làm rõ. Tạm dùng danh sách nhóm từ dữ liệu thử.
  - **Kiểm tra** bằng cách tạo rồi bỏ nháp. Không có số phiếu, thao tác đặt lịch hay thông báo gửi tới HR.
- [ ] **Đo chất lượng bản đầu tiên.** Chuẩn bị hai bộ hội thoại, mỗi bộ 50 tình huống theo [yêu cầu đánh giá](02-prd.md). Chỉ dùng bộ phát triển để so hai cách hướng dẫn mô hình. Lưu câu đúng, nguồn đúng và lỗi theo từng tình huống.
  - **Kiểm tra** bằng cách dựng lại từ dữ liệu mẫu. Quay liền mạch từ thư mời đến câu trả lời có hai nguồn và bản nháp. Giữ kín bộ kiểm tra cuối đến tuần 29.

**Kết thúc mốc 1.** An tự đăng nhập, xem lịch mới và mở được nguồn. Nếu An đọc được lịch của Bình hoặc tài liệu bị thu hồi, sửa quyền và thêm kiểm thử trước khi mở chức năng ghi.

<a name="giao-dich"></a>

## Tuần 5–8 · Kích hoạt tài khoản, gửi phiếu và nhận máy

<a name="tuan-5"></a>

### Tuần 5 · An chuyển sang tài khoản nhân viên

- [ ] **Nối đăng nhập công ty.** Dùng nhà cung cấp danh tính mô phỏng cho bản chạy cục bộ. Làm trang đăng nhập, xử lý kết quả trả về và liên kết tài khoản đã xác minh với đúng hồ sơ.
  - **Kiểm tra** với hai người trùng tên. Không tự gộp tài khoản. Đổi công ty hoặc dùng danh tính đã liên kết với người khác phải bị chặn.
- [ ] **Làm nút kích hoạt cho HR.** Trong cùng giao dịch, gắn tài khoản, cấp quyền nhân viên và thu hồi mọi thư cùng phiên mời. Yêu cầu An đăng nhập lại. Giao diện đọc quyền mới từ máy chủ.
  - **Kiểm tra** bằng cách để trang cũ mở khi HR kích hoạt. Trang cũ bị từ chối, tài khoản mới vẫn thấy lịch và công việc trước đó.
- [ ] **Hiển thị số ngày phép.** Nạp số dư thử theo kỳ. Làm `GET /me/leave-balance` và ghép với phần hướng dẫn nghỉ phép trong chat. Hiện ngày cập nhật.
  - **Kiểm tra** với ba tình huống riêng gồm còn 0 ngày, chưa có dữ liệu và chưa kích hoạt. Chỉ trường hợp đầu được hiện số 0. Không tạo đơn nghỉ.

<a name="tuan-6"></a>

### Tuần 6 · An gửi phiếu và IT trả lời

- [ ] **Cho gửi từ biểu mẫu.** Tạo nhóm HR và IT theo văn phòng, thành viên từng nhóm, phiếu, tin nhắn và lịch sử. Nối bản nháp với `POST /tickets` sau khi An xác nhận. Lưu phiếu, nội dung, phiên bản đầu và sự kiện cùng lúc.
  - **Kiểm tra** bằng cách tắt mô hình. An vẫn tự điền biểu mẫu, gửi phiếu và tìm lại trong **Phiếu của tôi**.
- [ ] **Chống gửi trùng và phục hồi sau mất mạng.** Mỗi lần An xác nhận, giao diện tạo một khóa chống gửi trùng (`Idempotency-Key`). Giữ khóa khi thử lại và cấu hình thời gian lưu trước khi chạy thử mất mạng. Làm `POST /operations/lookup`. Kiểm tra quyền trước khi trả kết quả đã lưu, kể cả sau khi thay đổi nhóm.
  - **Kiểm tra** bằng hai lần gửi đồng thời, ngắt mạng sau khi máy chủ lưu và dùng lại khóa với nội dung khác. Chỉ có một phiếu. Nội dung khác nhận lỗi xung đột.
- [ ] **Làm hàng chờ của HR và IT.** Cho nhận phiếu, thêm ghi chú, chuyển nhóm, trả lời công khai và đóng. Chủ phiếu được bổ sung hoặc hủy khi hợp lệ. Lưu mốc phản hồi đầu tiên đúng một lần.
  - **Kiểm tra** theo [quy trình phiếu](06-api-specification.md#ho-tro). Ghi chú không tính là phản hồi. Nhóm cũ mất quyền sau khi chuyển. Hủy đồng thời với trả lời chỉ có một thao tác thành công.

<a name="tuan-7"></a>

### Tuần 7 · Hai người cùng chọn một suất nhận máy

- [ ] **Làm màn hình cho IT chuẩn bị máy.** Tạo đợt, thành viên, khoảng rảnh, loại máy, kho thiết bị và sức chứa từng khung. Cho IT thêm máy, đánh dấu bảo trì và chỉnh sức chứa.
  - **Kiểm tra** bằng cách giảm sức chứa xuống dưới số đã đặt. Máy chủ phải từ chối. Máy đang bảo trì không xuất hiện trong số máy có thể giao.
- [ ] **Cho An chọn giờ.** Nối danh sách đợt và suất vào trang nhận máy. Loại giờ trùng lịch đón, sai văn phòng hoặc hết máy. Hiện giờ, địa điểm và loại máy trước khi xác nhận.
  - **Kiểm tra** với lịch đón 09:00–09:30. Suất 09:15 bị loại, 09:30 có thể chọn. Bỏ lựa chọn không giữ máy.
- [ ] **Ghi lịch trong một giao dịch.** Khi gọi `POST /me/bookings`, khóa hồ sơ, khung và thiết bị theo thứ tự thống nhất. Đọc lại điều kiện, giữ máy và ghi lịch. Lưu cả lần xác nhận hết suất để dùng cho báo cáo.
  - **Kiểm tra** bằng hai phiên độc lập cùng đặt suất cuối. Chỉ một người có mã hẹn. Người còn lại thấy giờ khác. Gửi lại kết quả hết suất không tạo thêm lượt thất bại.

<a name="tuan-8"></a>

### Tuần 8 · Đổi lịch, bàn giao và chạy lại bản thử

- [ ] **Đổi và hủy lịch.** Đổi thành công giữ mã hẹn, đổi thất bại giữ lịch cũ. Hủy trước giờ bắt đầu và trước khi bàn giao mới trả lại suất. Kiểm tra cả khi HR sửa lịch đón sau khi An đặt máy.
  - **Kiểm tra** bằng cách đổi sang giờ vừa hết chỗ rồi hủy lịch ban đầu hai lần. Máy và suất chỉ được giải phóng một lần.
- [ ] **IT xác nhận bàn giao.** Đối chiếu người, máy và lịch trên màn hình IT. Ghi lần giao, cập nhật công việc nhận máy và trang **Thiết bị của tôi**. Khi trả máy, kết thúc lần giao và giữ lịch sử.
  - **Kiểm tra** theo [quy trình nhận máy](06-api-specification.md#nhan-may). An không tự giao máy được. Một laptop không thể có hai người cùng giữ.
- [ ] **Đóng gói bản 160 giờ.** Từ bản sao kho mã mới, chạy theo README, nạp dữ liệu, chạy pytest và ghi vết đã lọc bằng Langfuse. Đo thời gian tìm giờ hẹn, tra giấy tờ, đặt máy và gửi phiếu.
  - **Kiểm tra** bằng cách tắt các dịch vụ AI và phân tích. Lịch, phiếu và bàn giao vẫn chạy. Kích hoạt tài khoản sau khi đã đặt máy và gửi phiếu vẫn giữ được cả hai.

**Bản tuần 8** dùng để trình diễn bốn công việc cơ bản. Nút yêu cầu cài phần mềm chỉ bật khi hoàn tất cả kiểm tra phê duyệt và xử lý ngoại lệ ở tuần 10.

<a name="phan-mem"></a>

## Tuần 9–10 · Cài phần mềm có Security xét duyệt

Cần có tài khoản đã kích hoạt, phiếu IT và lần giao máy còn hiệu lực. Dùng [sơ đồ trạng thái](03-diagram-flow.md) để kiểm tra các bước chuyển và [đặc tả cài phần mềm](06-api-specification.md#phan-mem) để nối từng nút trên giao diện. Cổng chỉ ghi nhận công việc mà IT thực hiện trên máy.

<a name="tuan-9"></a>

### Tuần 9 · Từ yêu cầu của An đến quyết định của Security

- [ ] **Tạo biểu mẫu xin cài DBeaver.** Cho chọn laptop đang giữ, tên phần mềm, phiên bản và mục đích. Hỗ trợ mở phiếu mới hoặc bổ sung yêu cầu vào phiếu IT đang mở. Tách nội dung đã xác nhận thành từng bản, giữ nguyên bản cũ.
  - **Kiểm tra** bằng phiên mời, máy của Bình và laptop An đã trả. Cả ba đều bị chặn. Khi An bổ sung trên phiếu cũ, mã phiếu và thời điểm phản hồi đầu tiên không đổi.
- [ ] **Tạo màn hình kiểm tra của Helpdesk.** Hiển thị máy, người đang giữ và dữ liệu đã xác nhận. Cho IT chọn người xét duyệt phù hợp rồi chuyển Security. Hiển thị riêng trạng thái phiếu, phê duyệt và cài đặt.
  - **Kiểm tra** bằng cách chuyển duyệt trước khi trả lời công khai. Phiếu vẫn còn chờ phản hồi. IT không có nút tự duyệt và cũng bị chặn khi gọi thẳng API.
- [ ] **Tạo hàng chờ của Security.** Chỉ hiện yêu cầu được giao. Cho yêu cầu bổ sung, duyệt, từ chối có lý do và thu hồi. Khi An sửa, lưu bản mới và đưa về Helpdesk kiểm tra. Tính hạn duyệt 168 giờ từ thời điểm máy chủ ghi quyết định.
  - **Kiểm tra** bằng tài khoản kiêm hai vai trò. Người gửi và người cài không được tự duyệt. Đổi máy hoặc phiên bản phần mềm làm quyết định trước mất hiệu lực. Sau khi duyệt, màn hình ghi **Đã duyệt, chờ cài**.

<a name="tuan-10"></a>

### Tuần 10 · IT cài đặt, xử lý lỗi và đóng phiếu

- [ ] **Ghi từng lần IT cài.** Kiểm tra lại quyền, lần giao máy, bản yêu cầu và hạn duyệt khi bắt đầu, thử lại và báo hoàn tất. Lưu người cài, thời gian, kết quả và lý do thử lại. Mỗi yêu cầu chỉ có một lần đang thực hiện hoặc tạm dừng.
  - **Kiểm tra** ở ba thời điểm trước hạn một giây, đúng hạn và sau hạn một giây. Chỉ thời điểm đầu có thể bắt đầu. Thử lại sau lỗi tạo lần mới, gửi lặp cùng khóa thì không.
- [ ] **Xử lý thu hồi giữa lúc cài.** Tạm dừng, yêu cầu IT ghi hiện trạng. Chưa cài xong thì ghi thất bại. Nếu đã cài, trình lại đúng nội dung. Khi Security từ chối, lưu biện pháp khắc phục, kết quả IT thực hiện và xác nhận của Security.
  - **Kiểm tra** cả hai nhánh. Duyệt lại thì IT hoàn tất đúng lần cài cũ với quyết định mới. Từ chối thì giữ phiếu mở đến khi Security xác nhận đã khắc phục. Không cho đổi phiên bản để bỏ qua bước này.
- [ ] **Kiểm tra kết quả trước khi đóng.** IT gửi thông báo công khai cuối cùng. Máy chủ kiểm tra tin thuộc đúng phiếu và kết quả là đã cài hợp lệ, bị từ chối và chưa cài, hoặc đã khắc phục xong. Chạy lại toàn bộ luồng bằng ba tài khoản riêng.
  - **Kiểm tra** theo ví dụ An gửi 09:10, IT trả lời 09:12 và đóng lúc 09:52. Thời gian đến phản hồi đầu là 2 phút, thời gian xử lý toàn phiếu là 42 phút. Lịch sử vẫn giữ quyết định đã thu hồi và lý do từ chối.

**Kết thúc mốc 2.** Chạy các [ca kiểm tra cơ sở dữ liệu](05-database-design.md#kiem-thu) và [ca nghiệm thu API](06-api-specification.md#kiem-thu) thuộc hai mốc đầu. Ghi rõ ca nào cần chờ mốc 3. Từ đây giữ một phiên bản chạy cục bộ để đối chiếu khi thêm từng dịch vụ mới.

<a name="du-lieu"></a>

## Tuần 11–14 · Đếm phiếu chờ và người chưa có lịch

Bắt đầu từ lịch sử và sự kiện đã lưu ở các tuần trước. Trước khi xử lý nhiều dữ liệu, tính tay một ví dụ nhỏ để biết kết quả đúng. Dùng [quy tắc báo cáo](02-prd.md#bao-cao) làm chuẩn.

<a name="tuan-11"></a>

### Tuần 11 · Phát lại hoạt động của hai công ty

- [ ] **Tạo bộ sinh hoạt động giả.** Mở rộng công ty thứ hai với mã nhân viên và mã tài liệu trùng công ty đầu. Tạo lịch, phiếu, chuyển nhóm, phản hồi, hủy và tình huống hết chỗ. Lưu tham số để có thể sinh lại đúng dữ liệu.
  - **Kiểm tra** bằng cách chạy hai lần với cùng tham số. Số người, số phiếu và kết quả từng công ty khớp nhau giữa hai lần chạy. Không đếm một lượt xem trang thành một nhân viên mới.
- [ ] **Chuẩn hóa sự kiện.** Đối chiếu hàng đợi sự kiện với [cấu trúc dùng chung](04-system-architecture.md). Mỗi thay đổi có đối tượng, phiên bản, công ty, thời điểm phát sinh và thông tin tối thiểu. Phân biệt lần thử hết chỗ với lịch đã đặt.
  - **Kiểm tra** bằng cách gây lỗi trước khi lưu xong. Giao dịch bị hủy không phát sự kiện. Hết suất được lưu thành công vẫn có sự kiện riêng dù chưa có lịch.
- [ ] **Chuyển thay đổi sang Kafka.** Dùng Debezium đọc các sự kiện đã lưu trong PostgreSQL. Ghi bản gốc vào kho tệp. Bên nhận nhận diện sự kiện đã xử lý và lưu mốc đọc để tiếp tục sau sự cố.
  - **Kiểm tra** bằng cách dừng bộ chuyển, tạo phiếu rồi chạy lại. Phiếu vẫn tạo được khi hệ thống chuyển tin dừng. Khi phát lại, số phiếu gốc không tăng.

<a name="tuan-12"></a>

### Tuần 12 · Cập nhật hàng chờ gần thời gian thực

- [ ] **Đếm số chờ bằng Flink.** Theo dõi trạng thái trước và sau của từng phiếu theo phiên bản. Tăng khi mở, giảm khi trả lời lần đầu hoặc hủy, chuyển số chờ giữa hai nhóm khi cần. Phát hiện phiên bản bị thiếu.
  - **Kiểm tra** với IT có 3 phiếu và HR có 2. Mở phiếu IT được 4 và 2. Chuyển sang HR được 3 và 3. Phát lại vẫn 3 và 3. Hủy còn 3 và 2.
- [ ] **Phát hiện người gặp hết chỗ hai lần.** Nhóm sự kiện theo người, công ty, văn phòng và giờ phát sinh. Gợi ý liên hệ IT khi hai lần riêng biệt cách nhau tối đa 10 phút. Lưu tin quá trễ để đối soát.
  - **Kiểm tra** với lần đầu lúc 09:30, bản phát lại 09:31 và lần mới 09:40. Chỉ lần 09:40 bật gợi ý. Nếu đã đặt thành công lúc 09:35 thì chưa gợi ý. Không tự gửi phiếu.
- [ ] **Nối số liệu vào giao diện.** Làm `GET /reports/queues` và phần gợi ý trên trang đặt máy. Hiển thị nhóm, số chờ và mốc đã xử lý đầy đủ. Nếu thiếu sự kiện, báo chưa đủ dữ liệu và so lại với lịch sử PostgreSQL.
  - **Kiểm tra** bằng cách bỏ qua một phiên bản rồi gửi tin cũ. Không hiện nhầm số 0 khi chưa biết kết quả. Sau khi đối soát, tổng từng nhóm phải khớp nguồn.

<a name="tuan-13"></a>

### Tuần 13 · Tạo báo cáo có thể xem lại theo ngày

- [ ] **Tổ chức kho lịch sử.** Tạo ba lớp dữ liệu Iceberg. Lớp gốc giữ sự kiện, lớp sạch loại bản lặp và chuẩn hóa, lớp báo cáo tổng hợp theo ngày, văn phòng và đợt. Dùng Spark để chuyển dữ liệu giữa các lớp.
  - **Kiểm tra** bằng một lô có tin trùng và thiếu trường bắt buộc. Giải thích được từng dòng bị loại. Không thay bản báo cáo tốt bằng dữ liệu lỗi.
- [ ] **Giữ lịch sử phòng ban.** Lưu từng khoảng hiệu lực của phân công và thời điểm hệ thống biết thay đổi. Ghép sự kiện với phòng ban tại lúc phát sinh.
  - **Kiểm tra** với An chuyển nhóm ngày 15. Một sự kiện ngày 14 đến vào ngày 16 vẫn tính cho nhóm cũ.
- [ ] **Tính người còn thiếu lịch.** Dựng lại lịch tại cuối ngày từ các lần đặt, đổi, hủy và giao máy. Nối với danh sách từng gặp hết chỗ. Làm báo cáo [người chưa có lịch](06-api-specification.md#bao-cao) cho HR và IT đúng phạm vi.
  - **Kiểm tra** với 5 người từng hết chỗ và 2 người đã có lịch hợp lệ. Báo cáo còn 3 người. Đặt thành công vào ngày sau không sửa ngược báo cáo ngày trước.

<a name="tuan-14"></a>

### Tuần 14 · Chạy bù khi thiếu dữ liệu

- [ ] **Lên lịch chạy bằng Airflow.** Cho chọn ngày xử lý, kiểm tra đầu vào, chạy Spark, so số dòng và chỉ công bố khi hợp lệ. Tách dữ liệu lỗi để sửa và chạy lại.
  - **Kiểm tra** bằng cách bỏ một ngày trong kho thử rồi chạy bù ngày đó hai lần. Tổng và khóa không đổi, các ngày khác giữ nguyên.
- [ ] **Đối chiếu hai nguồn bằng Trino.** So PostgreSQL và Iceberg tại cùng mốc chốt. Ghi rõ phiếu, lịch hoặc sự kiện gây sai lệch. Dùng DataHub để lần từ chỉ số về bảng và lô đầu vào.
  - **Kiểm tra** bằng một lô cố ý thiếu khóa. Báo cáo cũ vẫn mở được và hiển thị đúng ngày. Sau khi sửa, hai nguồn khớp tại mốc so sánh.
- [ ] **Chạy thử với 100.000 sự kiện gốc.** Lưu số khóa riêng biệt, tỷ lệ từng loại hoạt động, dung lượng, thời gian và bộ nhớ. Tách số lượng tin phát lại khỏi số gốc.
  - **Kiểm tra** bằng cách chạy lại trên cùng cấu hình. Chỉ tăng quy mô ở tuần 24 nếu kết quả đúng và đủ tài nguyên để chạy lại ít nhất một lần.

<a name="du-bao"></a>

## Tuần 15–18 · Dự báo thời gian đến phản hồi đầu tiên

Điều kiện bắt đầu là biết thời điểm mở phiếu, phản hồi công khai đầu tiên và số chờ của nhóm trước lúc mở. Mô hình dùng dữ liệu giả phải ghi **Mô phỏng**. Kết quả chỉ phản ánh bộ thử.

<a name="tuan-15"></a>

### Tuần 15 · Tạo dữ liệu học và cách dự báo đơn giản

- [ ] **Tính thời gian thực tế.** Lấy phút từ lúc mở đến phản hồi công khai đầu tiên. Ghi riêng phiếu hủy và phiếu chưa có phản hồi vào lúc chốt. Không dùng giờ đóng, phê duyệt hoặc cài xong.
  - **Kiểm tra** bằng phiếu DBeaver ở tuần 10. Nhãn phải là 2 phút. Phiếu chưa trả lời không được gán 0 phút.
- [ ] **Chia dữ liệu theo thời gian.** Dùng khoảng 60% đầu để học, 20% tiếp theo để chọn cấu hình và 20% cuối để đánh giá độc lập. Mỗi lần chốt chỉ lấy phản hồi đã biết tại thời điểm đó.
  - **Kiểm tra** với một phiếu mở trước ngày chốt nhưng trả lời sau ngày chốt. Không dùng phản hồi tương lai để huấn luyện.
- [ ] **Tạo kết quả đối chứng theo nhóm.** Tính thời gian mà 50% và 90% phiếu lịch sử đã được trả lời, gọi là P50 và P90. Lưu sai số trên tập điều chỉnh để có cơ sở so với mô hình.
  - **Kiểm tra** bằng nhóm nhỏ đã sắp thời gian chờ theo thứ tự. Đối chiếu kết quả với phép tính tay và báo số mẫu từng nhóm.

<a name="tuan-16"></a>

### Tuần 16 · Lấy đúng số phiếu đang chờ lúc An gửi yêu cầu

- [ ] **Nối số chờ từ Flink qua Feast vào Redis.** Lưu số chờ, nhóm, mốc xử lý đầy đủ và thời điểm dữ liệu sẵn sàng. Giữ bản lịch sử trong PostgreSQL để kiểm tra lại.
  - **Kiểm tra** bằng nhóm không có thay đổi suốt một giờ. Dữ liệu vẫn mới nếu hệ thống đã xử lý đủ tới hiện tại.
- [ ] **Chụp đầu vào ngay trước lúc mở phiếu.** Lưu nhóm ban đầu, loại yêu cầu, ca làm việc và số chờ đang biết. Khi không đọc được, ghi lý do thiếu rồi tiếp tục tạo phiếu.
  - **Kiểm tra** khi nhóm có 3 phiếu. An làm hàng chờ tăng lên 4 nhưng đầu vào của An vẫn là 3. Chuyển nhóm sau đó không sửa đầu vào đã lưu.
- [ ] **Đối chiếu ít nhất 100 trường hợp.** So giá trị dùng trực tiếp với lịch sử đã biết tại cùng thời điểm. Thêm chuyển nhóm, tin đến trễ, tin bị lặp và bản cập nhật sau lúc mở phiếu.
  - **Kiểm tra** từng chênh lệch. Không đưa đầu vào biết sau khi mở phiếu vào tập học. Nếu chưa giải thích được sai lệch, giữ dự báo ở chế độ ẩn.

<a name="tuan-17"></a>

### Tuần 17 · Huấn luyện và chọn phiên bản

- [ ] **Tạo quy trình huấn luyện chạy lại được.** Dùng Kubeflow Pipelines để chuẩn bị dữ liệu, huấn luyện và đánh giá. MLflow lưu phiên bản dữ liệu, cấu hình, mô hình, thời gian, tài nguyên và chi phí.
  - **Kiểm tra** bằng cách chạy lại cùng dữ liệu và cấu hình. Truy ngược được mô hình đến đúng tập học.
- [ ] **So hai cấu hình LightGBM với cách tính lịch sử.** Huấn luyện dự báo riêng cho P50 và P90. Đo sai số tuyệt đối trung bình của P50, sai số từng phân vị và tỷ lệ phiếu được trả lời trước P90. Tách kết quả theo nhóm.
  - **Kiểm tra** trên tập điều chỉnh, kể cả một đợt cao điểm. Báo riêng các phiếu bị loại và lý do. Giữ tập cuối chưa mở.
- [ ] **Chọn mô hình ứng viên.** Chốt giới hạn độ trễ và chi phí, lưu tiêu chí [chọn dự báo](02-prd.md#du-bao-thoi-gian-cho) và phiên bản có thể quay lại. Giữ cách tính lịch sử nếu mô hình mới không cải thiện đủ.
  - **Kiểm tra** bằng một bản cố tình kém hơn. Bản đó không được thay mô hình đang dùng.

<a name="tuan-18"></a>

### Tuần 18 · Hiển thị dự báo khi đủ dữ liệu

- [ ] **Nối FastAPI với KServe.** Xác nhận đã lưu phiếu trước khi gọi mô hình. Khi người dùng mở lại phiếu, chỉ hiển thị ước lượng trong lúc còn chờ phản hồi. Hiển thị phút tính từ lúc gửi và nhãn mô phỏng.
  - **Kiểm tra** bằng cách tắt KServe. An vẫn có số phiếu và trạng thái, nhưng không có thời gian ước lượng.
- [ ] **Ẩn kết quả không hợp lệ.** Kiểm tra độ mới, dữ liệu bị thiếu, số phút âm và P50 lớn hơn P90. Không tự lấy hàng chờ hiện tại để thay số đã thiếu.
  - **Kiểm tra** với độ trễ 59, 60 và 61 giây. Hai mốc đầu đủ mới. Mốc cuối phải ẩn. Sau khi IT phản hồi, dự báo cũng biến mất.
- [ ] **Theo dõi chất lượng bằng Evidently.** Tách lỗi lô dữ liệu khỏi xu hướng chất lượng giảm qua nhiều kỳ. Chỉ đề nghị học lại khi có đủ phản hồi thực tế để đối chiếu. Thử dừng rồi khởi động lại tiến trình lập chỉ mục tài liệu.
  - **Kiểm tra** bằng một lô lỗi và một chuỗi dữ liệu thay đổi kéo dài. Ghi quyết định xử lý từng trường hợp. Sau khi phục hồi, mỗi mục tài liệu chỉ có một kết quả.

<a name="tro-ly"></a>

## Tuần 19–22 · Cải thiện trợ lý và xếp lịch cho cả đợt

<a name="tuan-19"></a>

### Tuần 19 · Tìm đúng tài liệu với chi phí hợp lý

- [ ] **Tạo ba cách tìm trên cùng kho tài liệu.** Đo tìm theo nghĩa bằng Qdrant, kết hợp thêm tìm từ khóa BM25, sau đó xếp hạng lại kết quả. Giữ nguyên quyền và ngày áp dụng ở cả ba cách.
  - **Kiểm tra** trên 50 ca phát triển. Ghi tỷ lệ có đúng nguồn trong 5 kết quả đầu và thời gian tìm. Báo cả những câu không có nguồn hợp lệ.
- [ ] **So hai cấu hình mô hình trả lời.** Giữ nguyên máy, câu hỏi, nguồn và giới hạn độ dài. Mỗi lần chỉ thay một thông số của llama.cpp. Ghi trạng thái bộ nhớ đệm, thời gian đến từ đầu tiên, tốc độ sinh và bộ nhớ.
  - **Kiểm tra** xem câu trả lời có giữ đúng ngày, giờ, địa điểm và mục tài liệu. Loại cấu hình làm lộ dữ liệu, kể cả khi chạy nhanh hơn.
- [ ] **Chọn cách tìm và trả lời cho bản thử.** So độ đúng, thời gian và chi phí. Lưu ví dụ trước và sau với câu hỏi viết tắt, thiếu dấu, tài liệu mâu thuẫn và trường hợp vừa bị thu hồi quyền.
  - **Kiểm tra** theo mục tiêu đề xuất. Trong các ca cần tài liệu có nguồn chuẩn, ít nhất 80% tìm được đúng nguồn trong 5 kết quả đầu và ít nhất 85% trả lời đúng kèm đúng mục. Ghi số đạt trên tổng số đủ điều kiện.

<a name="tuan-20"></a>

### Tuần 20 · Giới hạn quyền của hai tác nhân AI

- [ ] **Tách tác nhân tra quy định và tác nhân hỗ trợ.** Dùng LangGraph điều phối. Cổng MCP kiểm tra [danh sách công cụ được phép](02-prd.md#quyen-tro-ly) và quyền người hỏi trước từng lần gọi. Giữ cách tách ý bằng quy tắc để so sánh.
  - **Kiểm tra** với “Em còn mấy ngày phép và xin nghỉ thế nào?”. Một nhánh đọc số dư, nhánh kia mở nguồn. Phiên mời chỉ nhận phần quy định được phép.
- [ ] **Giới hạn số lần gọi và thời gian.** Dùng chung bộ đếm cho cả hai tác nhân, kể cả gọi song song và thử lại. Bắt đầu tính giờ từ lần gọi công cụ đầu tiên. Bỏ kết quả đến muộn.
  - **Kiểm tra** với 5, 6 và 7 lần gọi, ngay trước và đúng 15 giây. Lần thứ 7 và thao tác chạm hạn phải bị chặn. Hai phiên khác nhau không dùng chung dữ liệu.
- [ ] **Kiểm tra hành động ngoài quyền.** Tạo tình huống yêu cầu AI tự xác nhận đặt máy, gửi phiếu, duyệt cài hoặc mở nguồn đã bị thu hồi. Dùng pytest kiểm tra bảng dữ liệu và Langfuse để xem chuỗi gọi đã lọc.
  - **Kiểm tra** bằng cách thử đủ bốn yêu cầu. Không phát sinh thay đổi nghiệp vụ hay lộ nguồn. Lưu bằng chứng công cụ bị chặn trước khi thực thi.

<a name="tuan-21"></a>

### Tuần 21 · Xếp giờ nhận máy cho cả đợt

- [ ] **Làm cách chọn giờ sớm nhất.** Tạo đầu vào cố định gồm người nhận, giờ rảnh, lịch bắt buộc, máy còn lại, suất và lịch đã chốt. Chọn giờ hợp lệ sớm nhất theo thứ tự An, Bình, Chi.
  - **Kiểm tra** với [bộ thử ba người](02-prd.md#xep-lich-ca-dot), tách riêng khỏi lịch đón ở tuần 1. Cách chọn lần lượt xếp được 2 trong 3 người dù còn suất 11:00.
- [ ] **Dùng OR-Tools để xét đồng thời.** Ưu tiên số người có lịch, sau đó giảm tổng phút chờ, cuối cùng giảm số lần đổi đề xuất. Giữ nguyên mọi lịch đã xác nhận.
  - **Kiểm tra** khi đủ suất phải xếp được 3 người. Bỏ suất 11:00 thì tối đa 2 người. Cả hai cách không được vi phạm điều kiện bắt buộc. Nếu hết giờ tính, ghi rõ chưa chứng minh tối ưu.
- [ ] **Đưa đề xuất lên cổng.** Lưu từng lần chạy, phương pháp, thời gian, danh sách đã xếp và lý do chưa xếp. IT xem cả đợt. An chỉ xem phương án của mình, xác nhận qua chức năng đặt lịch ở tuần 7.
  - **Kiểm tra** bằng cách để Bình lấy suất sau khi An xem đề xuất. An phải được báo hết chỗ khi xác nhận. Lúc mới xem đề xuất chưa có máy nào bị giữ.

<a name="tuan-22"></a>

### Tuần 22 · Đo khả năng hiểu câu hỏi tiếng Việt

- [ ] **Chuẩn bị bộ câu hỏi độc lập.** Nếu đủ dữ liệu, rà 1.200 câu [phân loại ý định](02-prd.md#phan-loai-cau-hoi). Chia 800 câu học, 200 câu chọn ngưỡng và 200 câu kiểm tra. Đánh dấu câu tạo bằng máy. Giữ các cách viết lại cùng một câu trong cùng tập.
  - **Kiểm tra** bằng câu “Em chưa có email và chưa nhận máy”. Phải có cả ý về tài khoản và thiết bị. Nếu chưa đủ dữ liệu, ghi số thực có và dùng tuần này để kiểm tra quy tắc tách ý.
- [ ] **So cách phân loại.** Trên tập điều chỉnh, so từ khóa, TF-IDF kết hợp hồi quy logistic và mô hình ngôn ngữ. Chỉ thử thêm BGE-M3 hoặc PhoBERT khi còn thời gian và tài nguyên.
  - **Kiểm tra** bằng điểm macro-F1, tỷ lệ tìm đủ từng ý, tỷ lệ chọn đúng toàn bộ nhóm xử lý, độ trễ và chi phí. Giữ cách đơn giản nếu cách mới chưa cải thiện.
- [ ] **Chạy thử toàn bộ luồng hội thoại.** So cách xử lý cố định và hai tác nhân trên cùng bộ phát triển. Ghi câu trả lời, nguồn, công cụ dự kiến và thực tế sau khi đã loại dữ liệu riêng.
  - **Kiểm tra** bằng một câu được gắn sai nhóm và một câu dẫn sai nguồn. Lỗi chọn nhóm không được cấp thêm quyền. Hệ thống đánh giá phải phát hiện trích dẫn sai.

<a name="van-hanh"></a>

## Tuần 23–26 · Dựng môi trường thử, đo tải và quay lui

Thử trên máy cá nhân trước. Trước khi dùng dịch vụ tính phí, xác định giới hạn chi phí, thời gian chạy và cách gỡ tài nguyên. Nếu chưa có môi trường cloud, thực hiện phần có thể chạy cục bộ và ghi rõ phần chưa kiểm chứng.

<a name="tuan-23"></a>

### Tuần 23 · Dựng lại dịch vụ trên môi trường sạch

- [ ] **Đóng gói từng dịch vụ.** Tạo gói chạy web, API, xử lý nền và mô hình. Dùng Helm triển khai lên Kubernetes thử nghiệm. Tách cấu hình khỏi mã và cấp quyền tối thiểu cho từng dịch vụ.
  - **Kiểm tra** bằng một lượt được phép và một lượt bị từ chối. Gài giá trị bí mật giả vào cấu hình thử, xác nhận nó không xuất hiện trong kho mã, gói phát hành hay nhật ký.
- [ ] **Tự động dựng và gỡ môi trường.** Dùng Terraform khai báo tài nguyên và Ansible cấu hình phần máy chủ cần thiết. Ghi cách phát hiện cấu hình bị thay đổi thủ công và cách đưa về cấu hình đã lưu.
  - **Kiểm tra** trên môi trường thử riêng. Thay một thông số, phát hiện sai lệch, sửa rồi chạy lại để xác nhận không còn thay đổi ngoài dự kiến.
- [ ] **Khôi phục mô hình đã chọn.** Lưu phiên bản mô hình, cấu hình và bộ câu hỏi mẫu. Nếu chạy trên GCP, nạp lại mô hình từ GCS trên máy sạch. Ghi rõ môi trường đã dùng.
  - **Kiểm tra** bằng cùng đầu vào trước và sau khôi phục. So kết quả, thời gian và chi phí. Gỡ tài nguyên không dùng và kiểm kê phần còn lại.

<a name="tuan-24"></a>

### Tuần 24 · Kiểm tra khả năng xử lý dữ liệu lớn hơn

- [ ] **Chuẩn bị bộ một triệu sự kiện.** Giữ cách sinh ở tuần 14, tăng số phiên và thêm giờ cao điểm. Dự tính dung lượng tệp tạm và chỗ trống cần cho một lần chạy lại.
  - **Kiểm tra** số sự kiện gốc, số người và phiếu riêng biệt trước khi chạy. Không tính bản phát lại vào quy mô gốc.
- [ ] **So hai cỡ dữ liệu.** Chạy 100.000 và 1.000.000 sự kiện trên cùng cấu hình nếu tài nguyên cho phép. Làm nóng một lượt rồi đo ba lần khi đủ thời gian. Ghi số lượt thực tế nếu phải dừng sớm.
  - **Kiểm tra** bằng số dòng, khóa, tổng theo nhóm và báo cáo cuối ngày. Báo cả thời gian, dung lượng, bộ nhớ, chi phí và lô bị loại.
- [ ] **Thử phục hồi giữa chừng.** Dừng tiến trình xử lý, khởi động lại từ mốc đã lưu, chạy bù một phân vùng và đối chiếu với lần chạy liền mạch.
  - **Kiểm tra** số phiếu chờ và người chưa có lịch phải khớp ở cùng thời điểm. Ghi thời gian phục hồi và số sự kiện phải đọc lại.

<a name="tuan-25"></a>

### Tuần 25 · Biết người dùng đang chờ ở đâu

- [ ] **Nối cảnh báo với nhật ký.** Dùng Prometheus và Grafana theo dõi thời gian, tỷ lệ lỗi và số yêu cầu. Dùng OpenTelemetry để lần theo một yêu cầu qua Jaeger đến nhật ký Loki và lượt chat tương ứng nếu có.
  - **Kiểm tra** bằng một lỗi dịch vụ lịch có chủ đích. Từ cảnh báo tìm được bước lỗi mà không cần xem mã đăng nhập hoặc nội dung phiếu.
- [ ] **Tạo kịch bản tải bằng Locust.** Chạy riêng 5, 10, 20 phiên web và 1, 2, 4 phiên chat đồng thời. Kiểm tra cả nội dung, đúng người và thời hạn. Ghi số bản sao dịch vụ khi KEDA điều chỉnh.
  - **Kiểm tra** bằng bản trả giờ cũ dù HTTP 200. Lượt đó phải được tính là lỗi. Báo số việc mỗi giây và thời gian mà 95% yêu cầu đã hoàn tất.
- [ ] **Tính độ tin cậy và chi phí.** Đếm số lượt hợp lệ, lượt đúng, quá hạn, sai nội dung và số lần thử lại. Chia toàn bộ chi phí, kể cả thử lại, cho số việc hoàn thành đúng.
  - **Kiểm tra** theo mục tiêu 99,9%, tương ứng tối đa 10 lỗi trên 10.000 lượt. Nếu chạy ít hơn, báo đúng mẫu đã đo. Không có việc nào đạt thì ghi chi phí mỗi việc chưa tính được.

<a name="tuan-26"></a>

### Tuần 26 · Phát hiện bản lỗi và tự quay về bản tốt

- [ ] **Tự động kiểm thử trước phát hành.** Mở rộng quy trình GitHub Actions của tuần đầu để kiểm thử quyền, gửi trùng, tranh suất, hạn 168 giờ và giới hạn công cụ. Kiểm tra cả thay đổi cấu trúc bảng với phiên bản ứng dụng trước.
  - **Kiểm tra** bằng cách đưa một lỗi có chủ đích vào nhánh thử. Quy trình phải dừng trước khi phát hành và chỉ rõ tình huống thất bại.
- [ ] **Kiểm tra gói triển khai.** Ký gói bằng Cosign và dùng Kyverno kiểm tra gói được phép chạy. Lưu bản ứng dụng, cấu hình và mô hình tương thích để có thể quay lui.
  - **Kiểm tra** bằng một gói hợp lệ và một gói chưa ký hoặc sai chữ ký. Chỉ gói hợp lệ được chạy trong môi trường thử.
- [ ] **Diễn tập quay lui khi có tải.** Cho bản thử trả 08:30 dù HR đã đổi thành 09:00. Dùng ca kiểm tra nội dung để dừng mở rộng và quay lại bản ứng dụng tốt. Giữ dữ liệu nghiệp vụ hiện tại.
  - **Kiểm tra** theo [luồng khôi phục](03-diagram-flow.md). Lịch phải là 09:00, quyền vừa thu hồi vẫn bị chặn và phiếu vừa gửi vẫn còn. Lưu thời gian phục hồi, số lượt ảnh hưởng và chi phí. Gỡ môi trường tính phí sau thử nghiệm.

<a name="ban-giao"></a>

## Tuần 27–30 · Kiểm tra độc lập và bảo vệ đồ án

<a name="tuan-27"></a>

### Tuần 27 · Tìm lỗi ở các trường hợp ít gặp

- [ ] **Kiểm tra phân quyền có hệ thống.** Sinh 1.200 tổ hợp từ 2 phạm vi công ty, 5 trạng thái tài khoản, 3 trường hợp văn phòng, 4 loại đối tượng, 5 đường truy cập và 2 thời điểm. Bổ sung riêng đổi quản lý, Helpdesk tự duyệt và Security tự xác nhận cài.
  - **Kiểm tra** kết quả mong đợi ở API, giao diện và dữ liệu đã lưu. Bộ kiểm tra quyền độc lập với bộ 1.200 câu tiếng Việt. Một trường hợp đọc sai quyền cũng chặn phát hành.
- [ ] **Thử thời điểm và thứ tự bất thường.** Dùng Hypothesis sinh khoảng giờ, chuỗi đặt, đổi, hủy và gửi lại. Dùng Testcontainers chạy thử với PostgreSQL sạch. Mô phỏng mất mạng ngay trước và sau khi lưu.
  - **Kiểm tra** không vượt sức chứa, không có máy giao đồng thời cho hai người, không ghi trùng và không thực hiện thay đổi chưa xác nhận. Với mỗi lỗi, giữ lại trường hợp nhỏ nhất tái hiện được.
- [ ] **Chạy lại các luồng từ trình duyệt.** Đối chiếu đủ 14 [tình huống nghiệm thu API](06-api-specification.md#kiem-thu) và 10 [tình huống cơ sở dữ liệu](05-database-design.md#kiem-thu). Ghi rõ phần đạt, lỗi và phần chưa chạy.
  - **Kiểm tra** mỗi lỗi đã sửa có kết quả trước và sau cùng một phép thử tự động để phát hiện nếu lỗi quay lại.

<a name="tuan-28"></a>

### Tuần 28 · Sửa điểm yếu đã đo được

- [ ] **Chọn một vấn đề có ảnh hưởng lớn.** Tổng hợp lỗi tuần 25–27. Sửa mọi lỗi chặn phát hành trước. Với thời gian còn lại, chọn một cải tiến có thể đo, chẳng hạn giảm số câu tìm nhầm mục tài liệu.
  - **Kiểm tra** bằng cách ghi kết quả ban đầu, dữ liệu thử, tiêu chí giữ thay đổi và giới hạn chi phí trước khi sửa.
- [ ] **Thay đổi một yếu tố.** Ví dụ chỉ đổi cách xếp hạng nguồn, giữ nguyên mô hình và câu hỏi. Chạy lại trên tập phát triển, đo độ đúng, độ trễ và chi phí.
  - **Kiểm tra** so sánh từng câu thay đổi kết quả. Quay về bản trước nếu chất lượng giảm, phát sinh lỗi quyền hoặc vượt chi phí đã chốt.
- [ ] **Khóa phiên bản sẽ đánh giá.** Lưu phiên bản Git, dữ liệu, mô hình, chỉ dẫn cho trợ lý, chỉ mục và cấu hình. Tách thay đổi chạy trên máy cá nhân sau tuần 26 khỏi bản từng chạy trên cloud.
  - **Kiểm tra** bằng cách dựng lại bản đã chọn trong môi trường sạch. Chỉ mở bộ kiểm tra cuối sau khi tái hiện được các kết quả mẫu.

<a name="tuan-29"></a>

### Tuần 29 · Đánh giá trên dữ liệu chưa dùng để chỉnh sửa

- [ ] **Đánh giá trợ lý tiếng Việt.** Mở 50 ca hội thoại cuối gồm 15 câu quy định, 10 câu ngày đầu, 10 câu sai quyền, 8 câu thiếu nguồn và 7 câu thao tác. Nếu đã huấn luyện bộ phân loại, đánh giá riêng 200 câu cuối.
  - **Kiểm tra** từng nguồn trích, công cụ, hành động thật và trường hợp từ chối. Ghi kết quả trên tổng số ca đủ điều kiện. Nếu sửa theo đáp án cuối thì phải dùng tập độc lập mới để đánh giá lại.
- [ ] **Đánh giá dự báo và xếp lịch.** So mô hình với cách tính lịch sử trên 20% dữ liệu cuối theo thời gian. Chạy hai cách xếp lịch với cùng đầu vào khi đủ và thiếu suất.
  - **Kiểm tra** báo sai số theo nhóm và tỷ lệ phản hồi trước P90. Với lịch, báo số người có lịch, người còn chờ, phút chờ, thời gian tính và số vi phạm bắt buộc. Chỉ chấp nhận phương án có 0 vi phạm.
- [ ] **So với cách làm thủ công.** Cho hai nhóm thực hiện cùng bốn việc ở tuần 8. Đổi cách làm và dùng hồ sơ tương đương để giảm ảnh hưởng do nhớ đáp án. Ghi số người tham gia và số lượt.
  - **Kiểm tra** so thời gian hoàn tất, số lần hỏi lại HR, số lần chuyển sai nhóm và tỷ lệ làm đúng. Nếu chỉ có dữ liệu mô phỏng, nêu giới hạn và không kết luận thay cho trải nghiệm nhân viên thật.

<a name="tuan-30"></a>

### Tuần 30 · Bàn giao bản chạy lại được

- [ ] **Viết README bằng các lệnh đã chạy thật.** Ghi yêu cầu máy, cách cấu hình, tạo bảng, nạp dữ liệu, đăng nhập thử, chạy kiểm thử, quay lui và dừng dịch vụ. Tách lệnh chạy sản phẩm chính khỏi lệnh chạy từng thí nghiệm.
  - **Kiểm tra** bằng bản sao Git sạch. Chỉ làm theo README từ đầu đến cuối. Sửa hướng dẫn nếu phải tự đoán thêm bước hoặc cần tệp chỉ có trên máy phát triển.
- [ ] **Tập hợp minh chứng.** Đối chiếu từng nội dung trong [khung chấm điểm đề xuất](02-prd.md#cham-diem) với kết quả đã chạy. Lưu nguồn dữ liệu, sơ đồ mới nhất, báo cáo đo, lỗi còn lại, chi phí và cách tái hiện.
  - **Kiểm tra** bằng cách chọn bất kỳ kết quả nào, tìm được phiên bản mã, cấu hình, dữ liệu đầu vào, lệnh chạy, kết quả thật và vị trí trong video. Phần chưa thử phải ghi rõ.
- [ ] **Quay video và diễn tập bảo vệ.** Dùng dữ liệu giả, chuẩn bị lại trạng thái ban đầu trước từng lượt quay. Gắn phiên bản bàn giao, phân biệt đoạn chạy trực tiếp với đoạn đã quay trên cloud.
  - **Kiểm tra** mở video, liên kết và tệp minh chứng từ một máy khác. Kiểm tra lần cuối không có bí mật, tài khoản thật hoặc tài nguyên trả phí bỏ quên.

**Kết thúc mốc 3.** Người khác có thể dựng lại sản phẩm từ kho mã, thực hiện hành trình của An, kiểm tra quyền, đối chiếu kết quả và biết chính xác phần nào mới là thử nghiệm.

## Lưu kết quả ngay sau từng mốc nhỏ

Dùng một thư mục trong `docs/reports/` cho mỗi lần chạy cần đưa vào báo cáo. Lưu kết quả thô trong `artifacts/` ngoài Git hoặc kho tệp riêng. Ghi phiên bản Git, cách tạo dữ liệu, cấu hình máy, lệnh đã chạy, thời gian, chi phí và đường dẫn tới kết quả đã lọc. Khi dựng video, bổ sung mốc thời gian tương ứng. Không lưu mã xác minh, thông tin xác thực hay nội dung riêng của người dùng.

Ví dụ dưới đây là mẫu để điền sau khi kiểm tra ở tuần 7.

| Nội dung | Cách ghi |
|---|---|
| Việc cần chứng minh | Hai người cùng xác nhận suất cuối, chỉ một người đặt được. |
| Chuẩn bị | Một khung còn một suất, hai máy phù hợp, An và Bình đều rảnh. Dùng hai phiên đăng nhập riêng. |
| Thực hiện | Gửi đồng thời hai xác nhận. Gửi lại yêu cầu của người không có lịch bằng khóa cũ. |
| Mong đợi | Một lịch, một máy được giữ, một lần hết chỗ. Gửi lại không làm tăng số lần hết chỗ. |
| Thực tế và quyết định | Điền số bản ghi quan sát được, liên kết kết quả kiểm thử, lỗi nếu có và quyết định giữ hay sửa. Chưa chạy thì để trống. |

## Kịch bản trình diễn trong 10 phút

| Thời gian | Thao tác trên màn hình | Điều cần chứng minh |
|---|---|---|
| 00:00–01:00 | An mở thư, nhập mã và thử xem lịch của Bình. | Đúng hồ sơ, sai quyền bị chặn. |
| 01:00–02:30 | An hỏi hai ý. HR đổi giờ và thu hồi một hướng dẫn. | Giờ mới xuất hiện ngay, không còn mở được nguồn cũ. |
| 02:30–04:00 | So hai cách xếp lịch trên bộ thử riêng, sau đó cho An và Bình tranh suất cuối. | Chỉ một lịch được giữ. Người còn lại có lựa chọn khác. |
| 04:00–05:30 | Gửi lại cùng phiếu IT, xem dự báo, phát lại sự kiện và trả lời phiếu. | Số chờ lần lượt là 3, 4, 4, 3. Phiếu có đúng một phản hồi đầu tiên. |
| 05:30–07:30 | Kích hoạt An, thử phiên cũ, IT giao máy. An xin cài DBeaver, Security duyệt rồi IT ghi kết quả. | Phiên mời hết hiệu lực. Phân biệt đã duyệt và đã cài. |
| 07:30–08:30 | Mở báo cáo người chưa có lịch và đối chiếu dữ liệu gốc. | Từ 5 người từng hết chỗ, 2 người đã có lịch, còn 3 người. |
| 08:30–10:00 | Xem cảnh báo bản trả sai giờ, quay lui và kiểm tra lại quyền. | Phục hồi lịch 09:00, giữ dữ liệu mới và nêu giới hạn của bản thử. |

## Nếu tiến độ chậm hơn dự kiến

| Tình huống | Cách điều chỉnh |
|---|---|
| Hết tuần đầu vẫn chưa đăng nhập được | Ưu tiên một thư mời, một hồ sơ và một lịch. Hoãn trang quản trị đầy đủ. Làm xong ca từ chối truy cập sai người trước khi nối AI. |
| Chỉ có 160 giờ | Bàn giao bản chạy thử tuần 8. Ghi phần duyệt phần mềm chưa hoàn thành và giữ chức năng xin cài ở trạng thái tắt. |
| Cần giữ giới hạn 560 giờ | Giữ 40 giờ cho Security. Dự kiến tiết kiệm 12 giờ ở tuần 22 bằng cách chỉ dùng quy tắc phân loại, 12 giờ ở tuần 24 bằng cách giữ bộ 100.000 sự kiện và 16 giờ ở tuần 28 bằng cách bỏ vòng tối ưu tùy chọn. Vẫn chạy kiểm tra quyền, phục hồi, đánh giá cuối và bàn giao. Ghi rõ minh chứng nào bị thiếu. |
| Trễ một đến hai tuần so với lịch 30 tuần | Dùng phần dự phòng còn lại cho lỗi tích hợp. Không thêm chức năng mới trong thời gian dự phòng. |
| Chưa đủ máy hoặc ngân sách | Chạy từng nhóm dịch vụ, ưu tiên bản cục bộ. Lưu quy mô thực đã đo, đánh dấu thử nghiệm cloud hoặc tải lớn chưa thực hiện. |
| Gặp lỗi đọc sai quyền, ghi trùng hoặc ghi khi chưa xác nhận | Dừng phát hành, tái hiện lỗi, sửa và chạy lại phép thử. Không bỏ kiểm tra này để kịp lịch. |

**Khung chấm điểm vẫn là đề xuất.** Khi nhận yêu cầu chính thức từ trung tâm, đối chiếu lại các mục cần minh chứng trước khi quyết định giảm phạm vi.
