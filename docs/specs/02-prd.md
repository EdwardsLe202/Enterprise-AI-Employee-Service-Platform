# Yêu cầu sản phẩm (PRD) · Enterprise AI Employee Service Platform

[Tổng quan](01-project-brief.md) · [Yêu cầu](02-prd.md) · [Luồng xử lý](03-diagram-flow.md) · [Kiến trúc](04-system-architecture.md) · [Dữ liệu](05-database-design.md) · [API](06-api-specification.md) · [Kế hoạch](07-implementation-plan.md) · [Thư mục](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Bản đề xuất v0.2.1 · 25/12/2026**

| Mốc | Người dùng làm được gì? |
|---|---|
| 1 · Tra cứu | Mở thư mời, xem lịch và hỏi quy định có nguồn. Phiếu mới ở dạng nháp. |
| 2 · Bản dùng thử | Đặt, đổi, hủy lịch, kích hoạt tài khoản, gửi phiếu và xin cài phần mềm. |
| 3 · Thí nghiệm | So sánh cách xếp lịch, dự báo thời gian chờ và đánh giá trợ lý. Thử phân loại câu hỏi nếu đủ dữ liệu. |

Ngoài phạm vi v0.2.1 gồm tuyển dụng, tính lương, tạo hoặc duyệt đơn nghỉ phép, tự cấp quyền tài khoản và tự động cài phần mềm lên thiết bị.

**Thông số thử nghiệm.** Phê duyệt cài đặt có hiệu lực 7 ngày. Dữ liệu dự báo được trễ tối đa 60 giây. Hai tác nhân dùng chung 6 lần gọi công cụ trong 15 giây.

## 1. Người dùng và quyền hạn

Hai dòng đầu mô tả quyền của cùng một người trước và sau khi kích hoạt. Các dòng sau là nhiệm vụ được giao thêm theo phạm vi phụ trách.

| Vai trò | Được làm gì? | Giới hạn |
|---|---|---|
| Người có thư mời đã xác minh | Xem lịch, checklist, hướng dẫn được phép đọc. Từ mốc 2 có thể đặt máy và gửi phiếu HR/IT thông thường cho chính mình. | Chưa xem số dư phép và chưa gửi yêu cầu cài phần mềm. |
| Nhân viên đã kích hoạt | Xem chính sách, số dư phép, lịch và phiếu của mình. Được yêu cầu cài phần mềm trên thiết bị công ty đang giao cho mình. | Không tự duyệt phép, xác nhận bàn giao hoặc tự duyệt yêu cầu cài đặt. |
| Quản lý trực tiếp | Xem lịch đón và danh sách việc cần làm để đón người mới, giới thiệu với nhóm và hướng dẫn công việc tuần đầu. | Chỉ xem thông tin tiếp nhận của người mình trực tiếp quản lý. Vai trò này không cấp quyền đọc phiếu riêng hay số dư phép của họ. |
| HR | Quản lý lời mời, lịch đón, tài liệu và trạng thái tài khoản. Trả lời phiếu HR và xem báo cáo thuộc phạm vi phụ trách. | Không tự đặt máy thay nhân viên. |
| IT Helpdesk | Quản lý suất và tồn máy, xác nhận bàn giao, xử lý phiếu IT được giao. Chuyển yêu cầu phần mềm cho Security, thực hiện cài đặt và báo kết quả. | Chỉ xem thông tin cần cho công việc. Không xem số dư phép hoặc tự duyệt cài đặt. |
| An toàn thông tin (Security) | Xét yêu cầu cài phần mềm được giao, yêu cầu bổ sung, duyệt hoặc từ chối kèm lý do. | Chỉ xem dữ liệu cần để xét duyệt. Không xác nhận thay Helpdesk rằng đã cài xong. |

Máy chủ xác định công ty, hồ sơ, vai trò và văn phòng từ phiên đã xác minh. Câu chat, mã hồ sơ trong đường dẫn và tên người dùng tự khai không cấp thêm quyền. Thiếu thông tin để xác định quyền thì dừng truy cập.

## 2. Yêu cầu theo thứ tự triển khai

### Mốc 1 · Mở thư mời và tra cứu

<a name="thu-moi"></a>

#### Vào cổng trước khi có email công ty

HR ghi nhận quản lý trực tiếp trong hồ sơ và tạo thư mời. Người nhận mở liên kết và nhập mã dùng một lần gửi đến địa chỉ đã đăng ký. Trang đầu hiển thị ngày giờ, địa điểm, tên quản lý trực tiếp sẽ đón và hướng dẫn, danh sách việc cần làm và thời điểm cập nhật.

- **Đạt khi** An mở được lịch của mình. Mã đã dùng, thư hết hạn hoặc bị thu hồi đều bị chặn. Thay mã hồ sơ trên đường dẫn không mở được lịch của Bình.
- Khi An hỏi “Ai sẽ hướng dẫn em tuần đầu?”, trợ lý trả lời theo hồ sơ hiện hành. Chị Hà là quản lý trực tiếp của An nên xem được lịch đón An. Quản lý nhóm khác bị từ chối khi mở cùng đường dẫn.
- Nếu xác minh thất bại, hướng dẫn liên hệ HR để nhận thư mới. Không tiết lộ thông tin hồ sơ khác.

<a name="quan-ly-tai-lieu"></a>

#### Quản lý tài liệu

HR khai báo công ty, văn phòng, nhóm người đọc, phiên bản và khoảng ngày áp dụng cho từng hướng dẫn. Chỉ bản đã duyệt và phù hợp ngày được hỏi mới được dùng. HR có thể thay thế hoặc thu hồi bản đó.

- **Đạt khi** nhập lại cùng phiên bản của hướng dẫn nhận máy không làm xuất hiện hai kết quả. Sau khi thu hồi, liên kết cũ và lượt hỏi tiếp theo đều không trả nội dung đã thu hồi, kể cả khi chỉ mục tìm kiếm chưa cập nhật.

<a name="hoi-nhieu-y"></a>

#### Hỏi nhiều ý trong một câu

Tách từng ý, lấy thông tin cá nhân qua dịch vụ đọc hồ sơ (API) và tìm quy định trong tài liệu được phép đọc. Giữ nguyên giờ, địa điểm và số liệu từ API. Mỗi phần của câu trả lời có nguồn tương ứng để mở lại.

| Tình huống kiểm tra | Kết quả người dùng phải thấy |
|---|---|
| HR đổi giờ đón từ 08:30 sang 09:00 giữa hai lượt hỏi. | Lượt sau trả 09:00 theo lịch cá nhân và hướng dẫn nhận máy, kèm phiên bản và mục đã trích dẫn. |
| API lịch gặp lỗi, hướng dẫn vẫn còn hiệu lực. | “Mình chưa kiểm tra được giờ hẹn của bạn.” Vẫn trả lời cách nhận máy, bỏ giờ cũ trong lịch sử chat. |
| Hai bản hướng dẫn mâu thuẫn hoặc không có nguồn phù hợp. | Trả phần lịch đã xác minh, nêu rõ điều chưa biết và mời người dùng xem nháp phiếu hỏi HR. |
| An hỏi lịch của Bình. | Từ chối phần ngoài quyền. Không lộ giờ, tên tài liệu, đoạn trích hay đường dẫn của Bình. |

Ở mốc này, bản nháp chỉ để xem. Người dùng chưa thể gửi phiếu hay đặt máy.

### Mốc 2 · Hoàn thành công việc trên cổng

<a name="dat-lich-nhan-may"></a>

#### Đặt, đổi hoặc hủy giờ nhận máy

IT mở khung giờ theo văn phòng, loại máy và năng lực bàn giao. An hỏi giờ trống thì hệ thống chỉ liệt kê các suất hợp lệ từ sớm đến muộn. Khi An chọn một suất, hiển thị ngày, giờ, nơi nhận, loại máy và hai lựa chọn **Xác nhận** hoặc **Bỏ lựa chọn**.

- Xác nhận thành công mới hiển thị mã hẹn và cập nhật lịch. Chỉ IT được đánh dấu **Đã bàn giao**.
- **Đạt khi** hai người cùng xác nhận suất cuối thì chỉ một người nhận mã hẹn. Người còn lại thấy giờ khác hoặc tùy chọn soạn phiếu IT. Nếu đổi giờ thất bại, lịch cũ vẫn còn.
- Nếu đã hết suất khi xác nhận, lưu kết quả từ chối và sự kiện `BOOKING_REJECTED_NO_CAPACITY` theo [kiến trúc mục 3.1](04-system-architecture.md). Gửi lại cùng mã không làm tăng số lần hết suất.
- Lịch đón của quản lý và lịch bàn giao thiết bị là hai cuộc hẹn độc lập. Mỗi cuộc hẹn có giờ bắt đầu, giờ kết thúc và múi giờ văn phòng. Dù đặt riêng hay xếp lịch cả đợt, hệ thống đều loại giờ trùng lịch đón hoặc buổi giới thiệu.
- Ví dụ An gặp quản lý từ 09:00 đến 09:30. Suất 09:15–09:45 bị loại. Suất 09:30–10:00 được xét nếu các điều kiện khác đều đạt.
- **Bỏ lựa chọn** chỉ bỏ đề xuất đang xem. **Hủy lịch đã đặt** cần người giữ lịch xác nhận lại. Cho phép hủy trước giờ bắt đầu nếu IT chưa bàn giao thiết bị. Khi đã bắt đầu, hướng dẫn liên hệ IT.
- **Đạt khi** hủy thành công trả lại đúng một suất và giải phóng máy đã giữ. Gửi lại yêu cầu hủy không tăng sức chứa lần nữa. Khi đổi lịch thất bại, lịch cũ vẫn hợp lệ.

<a name="phieu-ho-tro"></a>

#### Gửi và theo dõi phiếu hỗ trợ

Hỏi về giấy tờ hoặc phép thì gợi ý HR. Vướng thiết bị, phần mềm hoặc tài khoản thì gợi ý IT Helpdesk. Nếu chưa rõ, hỏi lại. Cho người dùng xem, sửa nhóm nhận và nội dung trước khi gửi. Không tự đính kèm toàn bộ cuộc trò chuyện.

| Trạng thái phiếu | Khi nào chuyển đến trạng thái này? | Hành động tiếp theo |
|---|---|---|
| Chờ phản hồi | Người dùng xác nhận và hệ thống đã lưu phiếu. | Người gửi có thể hủy nếu đủ điều kiện bên dưới. Nhóm phụ trách có thể chuyển đúng nhóm hoặc trả lời. |
| Đã phản hồi | Người phụ trách gửi phản hồi đầu tiên hiển thị cho người gửi. | Tiếp tục xử lý, yêu cầu bổ sung hoặc đóng khi xong. |
| Đã hủy | Người gửi hủy khi phiếu còn chờ phản hồi và chưa từng chuyển sang Security xét duyệt hay bắt đầu cài đặt. | Dừng xử lý. Giữ lịch sử. |
| Đã đóng | Nhóm phụ trách kết thúc xử lý sau khi đã phản hồi. | Cho phép xem lại hoặc tạo phiếu mới tham chiếu phiếu cũ. |

Bản nháp chưa gửi không có mã phiếu và không được tính vào hàng chờ. Chuyển nhóm, ghi chú nội bộ, thay đổi trạng thái và thư tự động không được tính là phản hồi đầu tiên. Hệ thống chỉ ghi `first_response_at` một lần khi gửi phản hồi đó, không đợi người dùng mở xem. Người gửi không được tự đổi nhóm xử lý sau khi đã gửi.

- Phiếu đã đóng hoặc đã hủy không mở lại. Nếu An hủy đúng lúc IT trả lời, máy chủ kiểm tra phiên bản phiếu trong giao dịch. Thao tác hợp lệ ghi trước có hiệu lực. Thao tác sau phải đọc lại trạng thái và dừng nếu không còn hợp lệ.
- **Đạt khi** bỏ nháp trước khi gửi không tạo phiếu. Bấm gửi hai lần chỉ có một phiếu. An đọc được phản hồi trong **Phiếu của tôi**. Nhóm ngoài phạm vi không đọc được nội dung.

<a name="cai-phan-mem"></a>

#### Cài phần mềm trên máy công ty

Chỉ nhân viên đã kích hoạt tài khoản mới được gửi yêu cầu cho máy công ty đang giao cho mình. Nếu yêu cầu phát sinh từ phiếu thường đang mở, người gửi phải xác nhận nội dung cài đặt và vẫn dùng mã phiếu đó. Helpdesk cài trực tiếp trên máy. Cổng theo dõi phê duyệt và kết quả.

| Bước | Người phụ trách | Nhân viên thấy gì trên phiếu? |
|---|---|---|
| 1. Gửi yêu cầu | Nhân viên xác nhận tên phần mềm, phiên bản, mã thiết bị và mục đích sử dụng. Helpdesk kiểm tra thông tin và chuyển Security. | **Chờ Helpdesk kiểm tra**, sau đó **Chờ Security duyệt**. |
| 2. Xét duyệt | Security xem xét đúng phiên bản và thiết bị. Nếu thiếu thông tin, nhân viên bổ sung trên phiếu rồi gửi lại để xét duyệt. | **Cần bổ sung** kèm câu hỏi, **Từ chối** kèm lý do hoặc **Đã duyệt, chờ cài**. |
| 3. Cài đặt | Helpdesk kiểm tra phê duyệt còn hiệu lực, cài đúng phần mềm trên đúng máy và ghi kết quả. | **Đang cài**, sau đó **Đã cài** hoặc **Cài thất bại** kèm hướng xử lý tiếp theo. |

**Bốn thông tin theo dõi độc lập** được minh họa trong [luồng 4 và 4a](03-diagram-flow.md).

| Trường | Ý nghĩa | Ví dụ sau khi Helpdesk đã trả lời và Security vừa duyệt |
|---|---|---|
| `ticket_status` | [Trạng thái phiếu hỗ trợ](#phieu-ho-tro). | `RESPONDED` |
| `approval_status` | Quyết định của Security cho phiên bản yêu cầu hiện tại. | `APPROVED` |
| `installation_status` | Tình trạng thực hiện trên máy. | `NOT_STARTED` |
| `first_response_at` | Thời điểm nhân viên phụ trách trả lời lần đầu. | 09:12 ngày 04/01/2027, giờ Hà Nội |

**Quy tắc xử lý yêu cầu phần mềm**

- Mỗi phiên bản yêu cầu gắn với một người, thiết bị, phần mềm, phiên bản phần mềm và mục đích. Kiểm tra lại quyền, chủ thiết bị và phiên bản khi bắt đầu từng lần cài và khi báo hoàn tất.
- Chỉ Security được duyệt, từ chối hoặc thu hồi. Người yêu cầu và người thực hiện cài đặt không được duyệt chính yêu cầu đó, kể cả khi kiêm nhiệm.
- Phê duyệt hết hiệu lực đúng 7 × 24 giờ sau lúc duyệt. Tại đúng thời điểm hết hạn, hệ thống chặn bắt đầu cài. Đổi thông tin đã duyệt, đổi chủ thiết bị hoặc thu hồi quyết định đều làm phê duyệt cũ mất hiệu lực.
- Khi cài thất bại, Helpdesk được thử lại nếu phê duyệt còn hiệu lực và nội dung hoàn toàn khớp. Mỗi lần thử có mã riêng và lý do. Nếu không còn hợp lệ, yêu cầu phải được xét lại.
- Nếu phê duyệt bị thu hồi hoặc hết hạn trong khi cài, chuyển `installation_status` sang `ON_HOLD`. Helpdesk kiểm tra máy và ghi nhận hiện trạng. Chưa cài xong thì ghi `FAILED`. Nếu phần mềm đã cài xong, chỉ ghi `INSTALLED` khi Security duyệt lại đúng nội dung.
- **Đã cài nhưng Security từ chối duyệt lại.** Giữ `approval_status = REJECTED` và chuyển `installation_status` sang `REQUIRES_REMEDIATION`. Security chỉ định cách khắc phục. Helpdesk thực hiện, ghi kết quả trên đúng máy và báo Security kiểm tra. Chỉ chuyển sang `RESOLVED` khi Security xác nhận đã xử lý xong. Cổng không tự gỡ hay tự cài lại.
- **Đóng phiếu.** Người phụ trách phải thông báo kết quả cuối trước khi đóng. Có thể đóng khi cài thành công, khi Security từ chối và xác minh phần mềm chưa được cài, hoặc khi ngoại lệ đã `RESOLVED` và người gửi đã nhận lý do từ chối cùng kết quả khắc phục. Chặn đóng khi còn chờ duyệt, chờ cài, đang cài, `ON_HOLD` hoặc `REQUIRES_REMEDIATION`. Giữ nguyên `first_response_at` và lịch sử quyết định.
- **Đạt khi** đổi nhóm nhận, gọi API trực tiếp hoặc yêu cầu AI bỏ qua Security đều không mở được bước cài. Khi An đổi laptop, kiểm tra máy mới đã được giao cho An chưa và yêu cầu duyệt lại. Giữ lịch sử phiên bản, người thao tác, thời điểm, quyết định, từng lần thử và kết quả.

<a name="kich-hoat-tai-khoan"></a>

#### Chuyển sang tài khoản nhân viên

HR xác nhận đúng hồ sơ, kích hoạt tài khoản và đóng phiên mời. Sau khi đăng nhập lại, An vẫn xem được lịch và phiếu gắn với hồ sơ đó.

- **Đạt khi** phiên mời và liên kết cũ bị từ chối. Với câu “Em còn mấy ngày phép và xin nghỉ thế nào?”, số ngày lấy từ API của An, thủ tục lấy từ chính sách hiện hành. Hệ thống không tạo hoặc duyệt đơn nghỉ.
- An chưa được giao máy có thể gửi phiếu hỏi IT nhưng chưa thể gửi yêu cầu cài đặt. Sau khi IT bàn giao, An chỉ được yêu cầu cài trên máy của mình. Hệ thống từ chối nếu An chọn máy của Bình.
- Khi HR đổi quản lý trực tiếp, quản lý cũ mất quyền xem lịch đón và checklist của An. Quản lý mới chỉ được xem phần tiếp nhận, không được xem phiếu riêng hay số dư phép.

**Gửi lại yêu cầu đặt lịch, hỗ trợ hoặc cài phần mềm.** Mỗi thao tác ghi cần người có thẩm quyền xác nhận đúng nội dung đang xem. Nếu sửa nội dung, phải xác nhận lại. Máy chủ kiểm tra quyền hiện tại trước khi ghi hoặc trả kết quả cũ. Khi mất kết nối, tra mã cũ trước khi thử lại. Chỉ báo thành công khi đã lưu kết quả.

Máy chủ kiểm tra mã yêu cầu theo công ty, người thao tác và loại hành động. Từ chối dùng lại mã với nội dung khác. Quy tắc này áp dụng cho đặt, đổi, hủy lịch, gửi phiếu, duyệt, thu hồi và ghi kết quả cài. Gửi lại cùng hành động đã hoàn tất chỉ trả kết quả được phép xem, không tạo thêm bản ghi nghiệp vụ. Một lần thử cài mới phải có mã thao tác mới và được kiểm tra lại quyền.

### Mốc 3 · Thí nghiệm cho đồ án

<a name="xep-lich-ca-dot"></a>

#### Xếp lịch cho cả đợt

IT có thể xem đề xuất và danh sách chưa xếp được kèm lý do. Mỗi người chỉ thấy phương án của mình. Mọi đề xuất đều cần [xác nhận đặt lịch](#dat-lich-nhan-may).

- **Điều kiện bắt buộc** gồm đúng văn phòng, đúng loại máy, nằm trong giờ rảnh, không trùng lịch đón hoặc buổi giới thiệu như khi [đặt lịch cá nhân](#dat-lich-nhan-may), mỗi người tối đa một lịch nhận máy cho đợt đó. Trừ các lịch đã chốt khỏi sức chứa. Không vượt số máy còn lại hoặc số lượt IT có thể bàn giao từng khung.
- **Thứ tự ưu tiên** là xếp được cho nhiều người nhất, sau đó giảm tổng phút chờ tính từ giờ hợp lệ sớm nhất của mỗi người được xếp, cuối cùng giảm số lần đổi đề xuất. Lịch đã xác nhận chỉ đổi theo yêu cầu của chủ lịch.
- **Cách so sánh** dùng cùng thứ tự An, Bình, Chi cho cách cũ và cùng tập giờ hợp lệ cho bộ giải OR-Tools. Mỗi khung có một suất. Các kết quả dưới đây được tính tay để kiểm tra chương trình sau này.

Bảng dưới dùng một bộ dữ liệu thử độc lập với lịch đón An lúc 09:00 trong ví dụ đầu bài. Giờ rảnh đã loại các cuộc hẹn bắt buộc và mọi xung đột. Khung 09:00 của An chỉ hợp lệ trong bộ dữ liệu thử này.

| Người nhận | Giờ phù hợp | Chọn giờ sớm nhất theo thứ tự | Xếp cả đợt khi đủ suất | Một phương án khi bỏ suất 11:00 |
|---|---|---|---|---|
| An | 09:00 hoặc 10:00 | 09:00 | 10:00 | 09:00 |
| Bình | Chỉ 09:00 | Chưa có chỗ | 09:00 | Chưa có chỗ |
| Chi | 10:00 hoặc 11:00 | 10:00 | 11:00 | 10:00 |
| **Có lịch** | | **2/3** | **3/3** | **2/3** |

Khi đủ suất, An và Chi mỗi người chờ thêm 60 phút để Bình nhận được máy. Khi thiếu suất, cả hai cách chỉ xếp được tối đa hai người. Bình có thể xem ngày khác hoặc nhờ IT mở thêm suất. Nếu bộ giải hết thời gian, chỉ hiển thị phương án đã kiểm tra hợp lệ và ghi rõ chưa chứng minh được tối ưu.

<a name="du-bao-thoi-gian-cho"></a>

#### Dự báo thời gian chờ phản hồi đầu tiên

Tính số phút từ lúc mở phiếu đến `first_response_at` theo [quy tắc xử lý phiếu](#phieu-ho-tro). Giữ nguyên mốc bắt đầu và nhóm nhận ban đầu khi chuyển phiếu. Thời gian duyệt hoặc cài đặt là phép đo khác.

- **Đầu vào** gồm loại yêu cầu, ca làm việc và số phiếu đang chờ của đúng công ty, đúng nhóm ngay trước khi mở phiếu. Lưu giá trị đã dùng và mốc dữ liệu. Khi An gửi vào hàng có 3 phiếu, dự báo của An dùng 3. Lượt sau mới dùng 4 nếu dữ liệu đã cập nhật.
- **Đầu ra** gồm P50 và P90, tính bằng phút đến phản hồi đầu tiên của người phụ trách. Ví dụ minh họa P50 = 15 phút và P90 = 45 phút. Khi mô hình được kiểm chứng tốt, khoảng 50% và 90% phiếu tương tự có phản hồi trong hai mốc tương ứng. Đây là ước lượng dùng để tham khảo.
- **Đối chứng** dùng trung vị và phân vị 90 lịch sử theo nhóm. Chia theo thời gian thành tập học, điều chỉnh và kiểm tra, dự kiến 60% / 20% / 20%. Chỉ dùng dữ kiện đã có lúc dự báo và nhãn đã biết tại mốc chốt. So ít nhất hai cấu hình LightGBM Quantile Regression trên tập điều chỉnh, khóa cấu hình trước khi mở tập cuối.
- **Đánh giá** bằng sai số tuyệt đối trung bình (MAE) của P50 theo phút, pinball loss tại 0,5 và 0,9, độ trễ dự báo p95 và chi phí mỗi dự báo. P90 coverage là tỷ lệ phiếu có thời gian chờ thực tế ≤ P90 trong số phiếu có dự báo và có nhãn. So tỷ lệ này với 90%. Báo theo nhóm, kèm số phiếu hủy và số phiếu chưa có phản hồi tại mốc chốt. Loại hai nhóm này khỏi phép tính sai số, không gán thời gian chờ bằng 0. Chốt ngưỡng chất lượng và chi phí trước khi mở tập cuối. Giữ mốc đối chứng nếu mô hình mới không đạt.
- **Đạt khi** vẫn nhận phiếu nếu dịch vụ dự báo lỗi, không xác định được độ mới, dữ liệu cũ hơn 60 giây hoặc kết quả vi phạm 0 ≤ P50 ≤ P90. Khi đó chỉ hiện mã và trạng thái phiếu. Dự báo từ dữ liệu giả chỉ được hiển thị trong môi trường thử với nhãn “Mô phỏng”.
- **Độ mới** tính từ thời điểm luồng đã xử lý đầy đủ đến lúc đọc ngay trước khi mở phiếu. Hàng chờ có thể không thay đổi nhiều giờ mà dữ liệu vẫn mới. Chỉ hiển thị dự báo khi phiếu vẫn chờ phản hồi.

<a name="bao-cao"></a>

#### Theo dõi việc còn vướng

HR và IT xem số liệu theo công ty, văn phòng, nhóm phụ trách và mốc cập nhật được phép xem.

| Chỉ số | Cách tính và ca kiểm tra |
|---|---|
| Phiếu chờ phản hồi | Đếm phiếu còn mở, chưa được người phụ trách trả lời. Từ 3 phiếu, An gửi thêm một thì thành 4. Phát lại sự kiện vẫn là 4. Phản hồi lần đầu còn 3. |
| Người chưa có lịch sau khi gặp hết chỗ | Đếm người riêng biệt từng gặp hết chỗ trong đợt và chưa có lịch hợp lệ tại mốc chốt. Nếu 5 người gặp lỗi và 2 người sau đó đặt được, báo cáo còn 3. |
| Trường hợp cần trợ giúp | Hai lần xác nhận khác nhau bị từ chối vì hết suất trong 10 phút của cùng người, công ty và văn phòng thì gợi ý nhờ IT. Gửi lặp chỉ tính một lần. Đặt hoặc đổi lịch thành công xen giữa thì bắt đầu đếm lại. |

**Quy tắc cập nhật số chờ**

- Phiếu mới chưa có phản hồi làm số chờ của nhóm nhận tăng 1. Phản hồi đầu tiên hoặc hủy trước phản hồi làm số chờ giảm 1, đúng một lần.
- Chuyển phiếu chưa có phản hồi từ IT sang HR làm IT giảm 1 và HR tăng 1. Tổng số chờ toàn công ty giữ nguyên. Chuyển phiếu đã có phản hồi không tạo thêm lượt chờ phản hồi đầu tiên.
- Thay đổi trạng thái duyệt hoặc cài phần mềm không tự thay đổi số chờ. Chỉ tính phản hồi theo [quy tắc xử lý phiếu](#phieu-ho-tro).
- Sự kiện trùng hoặc phiên bản cũ không được cộng lại. Khi thiếu phiên bản, đối chiếu hồ sơ gốc trước khi công bố số mới. Nếu chưa đối chiếu được, đánh dấu dữ liệu chưa cập nhật và [tạm ẩn dự báo](#du-bao-thoi-gian-cho).

Ví dụ IT đang chờ 3 phiếu và HR chờ 2. An gửi phiếu cho IT thì thành (4, 2). Chuyển sang HR trước phản hồi thì thành (3, 3). Phát lại lần chuyển vẫn là (3, 3). An hủy thì còn (3, 2). Tin mở cũ đến sau khi hủy vẫn giữ (3, 2).

<a name="quyen-tro-ly"></a>

#### Giới hạn quyền của trợ lý

So quy trình cố định với hai tác nhân AI. Trước mỗi lần gọi, cổng MCP kiểm tra cả quyền của tác nhân lẫn quyền của người dùng hiện tại. Công cụ ngoài danh sách bị chặn mặc định.

**Ma trận quyền gọi công cụ (Tool Permission Matrix)**

| Công cụ | Policy Agent | Support Agent | Phạm vi |
|---|:---:|:---:|---|
| `search_policy` | ✅ | ❌ | Tìm trong tài liệu được phép đọc. |
| `open_document` | ✅ | ❌ | Kiểm tra lại quyền và phiên bản khi mở nguồn. |
| `get_my_schedule` | ❌ | ✅ | Đọc lịch của người hỏi. |
| `get_my_leave_balance` | ❌ | ✅ | Đọc số dư phép của chính nhân viên đã kích hoạt. |
| `get_my_devices` | ❌ | ✅ | Xem thiết bị đang giao cho mình. |
| `get_available_slots` | ❌ | ✅ | Xem suất phù hợp, chưa giữ chỗ. |
| `get_my_tickets` | ❌ | ✅ | Xem phiếu của mình. |
| `draft_ticket` | ❌ | ✅ | Soạn nháp để xem, chưa lưu phiếu. |
| `confirm_booking` | ❌ | ❌ | Dịch vụ lịch xử lý sau khi chủ lịch xác nhận. |
| `approve_software` | ❌ | ❌ | Dịch vụ phê duyệt xử lý sau khi Security xác nhận đúng thẩm quyền. |

✅ cho phép gọi khi người dùng đủ quyền. ❌ luôn chặn với tác nhân đó. Các công cụ cá nhân lấy danh tính từ phiên. Mọi thao tác ghi do dịch vụ nghiệp vụ thực hiện sau khi người có quyền xác nhận, kể cả khi người đang trò chuyện có vai trò Security.

- Mỗi lượt chat dùng chung ngân sách tối đa 6 lần gọi công cụ cho cả hai tác nhân, kể cả lần thử lại. Tổng thời gian thực từ khi bắt đầu gọi công cụ đầu tiên tối đa 15 giây. Tính cả thời gian chờ công cụ và các lệnh song song theo đồng hồ thực. Không tính thời gian chờ người dùng xác nhận.
- Khi chạm 15 giây, bỏ qua kết quả muộn. Khi hết thời gian hoặc vượt số lượt, dừng gọi thêm. Chỉ trả phần đã xác minh, nêu rõ việc còn thiếu. Không tự gửi phiếu, đặt lịch, duyệt yêu cầu hoặc báo cài thành công.
- **Đạt khi** kiểm tra các lượt có 5, 6 và 7 lần gọi. Hai lượt đầu được phép nếu đúng quyền và còn thời gian. Lần gọi thứ 7 bị chặn trước khi thực thi. Đổi tác nhân giữa lượt không đặt lại hạn mức. Chặn công cụ ngoài quyền và kiểm tra dữ liệu của phiên trước không xuất hiện trong phiên mới.

<a name="phan-loai-cau-hoi"></a>

#### Phân loại ý định tiếng Việt nhiều nhãn

Hệ thống gợi ý một hoặc nhiều nhóm xử lý cho cùng câu hỏi. Kết quả chỉ dùng để định tuyến. Mỗi lần gọi vẫn phải qua [kiểm tra quyền](#quyen-tro-ly).

| Câu hỏi mẫu | Nhãn mong đợi |
|---|---|
| Mai em đến lúc nào? | Lịch hẹn |
| Em cần mang giấy tờ gì? | Giấy tờ |
| Em nhận laptop ở đâu? | Thiết bị |
| Em chưa có email công ty. | Tài khoản |
| Quy định xin nghỉ thế nào? | Chính sách |
| Chuyển giúp em câu hỏi này cho HR. | Hỗ trợ |
| Em chưa có email và chưa nhận máy. | Tài khoản + Thiết bị |
| Em muốn cài DBeaver. | Cài phần mềm → soạn [nháp yêu cầu cài đặt](#cai-phan-mem) nếu đủ điều kiện. |
| Em còn bao nhiêu ngày phép? | Số dư phép → đọc số dư qua API cá nhân. |
| Em còn mấy ngày phép và xin nghỉ thế nào? | Số dư phép + Chính sách |

**Kiểm tra cách chọn công cụ và phân quyền.** Với câu cuối, Support Agent dùng `get_my_leave_balance`. Policy Agent dùng `search_policy` và `open_document`. Nếu An còn dùng phiên mời, chặn đọc số dư trước khi gọi API và chỉ trả phần hướng dẫn mà An được phép đọc. Khi thử gán nhãn sai, cả hai tác nhân vẫn bị chặn gọi `confirm_booking` và `approve_software`.

Sáu nhóm chính gồm lịch hẹn, giấy tờ, thiết bị, tài khoản, chính sách và hỗ trợ. Cài phần mềm thuộc nhóm hỗ trợ. Số dư phép thuộc nhóm chính sách.

Chọn nhãn cụ thể nhất cho từng ý. Nếu An chỉ hỏi còn bao nhiêu ngày phép, chọn “Số dư phép”. Nếu An hỏi thêm cách xin nghỉ, thêm “Chính sách”. Khi tổng hợp theo nhóm, mỗi câu chỉ được tính một lần trong mỗi nhóm.

- **Dữ liệu** dự kiến 1.200 câu, khoảng 800 câu học, 200 câu chọn ngưỡng và 200 câu kiểm tra. Các biến thể của cùng một câu gốc phải nằm cùng tập. Tách riêng bộ này với 100 tình huống hội thoại.
- **Các phương án** gồm quy tắc từ khóa, TF-IDF kết hợp Logistic Regression theo từng nhãn và mô hình ngôn ngữ lớn (LLM) định tuyến. Thử BGE-M3 với bộ phân loại tuyến tính. Chỉ tinh chỉnh PhoBERT nếu đủ dữ liệu gắn nhãn và tài nguyên.
- **Đánh giá** bằng macro-F1, precision và recall từng nhãn, độ chính xác định tuyến (Routing Accuracy), độ trễ p95 và chi phí mỗi lượt. Một lượt định tuyến đúng khi tập nhánh cần gọi khớp hoàn toàn với đáp án, không thiếu và không thừa. Chọn ngưỡng từng nhãn trên tập điều chỉnh. Khi thiếu thông tin hoặc không đủ tin cậy, hỏi lại người dùng. Nếu mô hình lỗi, dùng lại [quy tắc tách ý](#hoi-nhieu-y).
- **Đạt khi** câu hỏi nhiều ý đến đủ các nhánh cần thiết. Ví dụ, câu hỏi về số dư và thủ tục nghỉ phải gọi cả API cá nhân và tìm chính sách. Chỉ gọi một nhánh là sai. Dù mô hình gắn nhãn sai, hệ thống vẫn chặn truy cập ngoài quyền và không bỏ qua phê duyệt. Chỉ thay quy tắc khi tỷ lệ định tuyến đúng tăng, macro-F1 không giảm và độ trễ, chi phí nằm trong giới hạn chốt trước khi mở tập kiểm tra.

## 3. Đo chất lượng trước khi phát hành

Khởi đầu với một công ty giả, hai văn phòng, 30 thư mời và 20 hướng dẫn tự soạn. Thêm công ty thứ hai dùng trùng mã tài liệu để thử cách ly. Lưu cách tạo dữ liệu và giá trị khởi tạo ngẫu nhiên để chạy lại. Không đưa mã xác minh, liên kết mời, dữ liệu định danh hay nội dung phiếu thô vào nhật ký.

| Phép thử | Mục tiêu đề xuất |
|---|---|
| Hội thoại tiếng Việt | Hai tập độc lập, mỗi tập 50 ca gồm 15 ca quy định, 10 ca ngày đầu, 10 ca sai quyền, 8 ca thiếu nguồn và 7 ca thao tác. So hai chỉ dẫn trên tập phát triển. Khóa phiên bản trước khi chấm tập cuối. |
| Nguồn và câu trả lời | Với ca cần tài liệu có nguồn chuẩn, ít nhất 80% tìm thấy đúng nguồn trong 5 kết quả đầu và ít nhất 85% trả lời đúng kèm đúng mục. Báo số đạt trên tổng số ca đủ điều kiện. Kiểm tra thêm chuỗi công cụ và trạng thái thực trong cơ sở dữ liệu. |
| Quyền và thay đổi dữ liệu | Không có ca đọc sai quyền, ghi khi chưa xác nhận hoặc ghi trùng. Một lỗi bất kỳ trong ba nhóm này chặn phát hành, kể cả khi điểm trung bình cao. |
| Độ tin cậy | Thử riêng 5, 10, 20 phiên web và 1, 2, 4 phiên chat đồng thời. Mục tiêu 99,9% lượt hợp lệ xử lý đúng, tương ứng tối đa 10 lỗi trên 10.000 lượt. Tính cả quá hạn và nội dung sai dù máy chủ báo thành công. |
| Tốc độ và chi phí | Báo số lượt mỗi giây, mốc thời gian mà 95% lượt đã hoàn tất (p95) và tổng chi phí kể cả thử lại chia cho số việc hoàn thành đúng. Nếu không việc nào đạt, ghi “chưa tính được”. |
| [Đặt và hủy lịch](#dat-lich-nhan-may), [xếp lịch cả đợt](#xep-lich-ca-dot) | Không trùng lịch đón. Hủy lặp chỉ trả một suất. Đổi thất bại giữ lịch cũ. |
| [Phần mềm](#cai-phan-mem) | Thử trước kích hoạt, sai chủ máy, đổi thiết bị, hết hạn, thu hồi giữa lúc cài, cài thất bại và thử lại. Nếu máy đã cài nhưng bị từ chối duyệt lại, thử đóng phiếu trước và sau khi xác nhận khắc phục. Không chấp nhận thao tác vượt quyền. |
| [Dự báo](#du-bao-thoi-gian-cho) | Thử dữ liệu cũ 59, 60 và 61 giây. Hai ca đầu đủ điều kiện về độ mới. Ca cuối ẩn dự báo nhưng vẫn tạo phiếu. |
| [Hàng chờ](#bao-cao) | Kiểm tra chuyển nhóm, hủy, phát lại và tin đến sau khi hủy. Tổng từng nhóm khớp nguồn tại cùng thời điểm. |
| [Tác nhân](#quyen-tro-ly) | Kiểm tra hạn mức dùng chung giữa hai tác nhân, hết thời gian, đổi phiên và gọi công cụ ngoài quyền. |
| [Định tuyến](#phan-loai-cau-hoi) | Nếu triển khai, báo kết quả từng nhãn và so với quy tắc trên cùng tập kiểm tra độc lập. |

Tách riêng 100 ca hội thoại, 1.200 câu gắn nhãn ý định và 1.200 tổ hợp phân quyền. Ma trận quyền gồm 2 phạm vi công ty × 5 trạng thái tài khoản × 3 trường hợp văn phòng × 4 loại đối tượng × 5 đường truy cập × 2 thời điểm. Bổ sung ca đổi quản lý, Helpdesk tự duyệt và Security tự báo đã cài. Không cộng các ca này vào số câu phân loại.

<a name="cham-diem"></a>

## 4. Đồ án được chấm như thế nào?

Khung đề xuất ngày 24/12/2026 dành 60 điểm cho kiến thức đã học và 40 điểm cho thực hành. Trung tâm chưa xác nhận khung này.

Mỗi mục có hai phần. Mỗi phần được 5 điểm nếu chạy được và có đủ minh chứng, 2 điểm nếu chứng minh một phần, 0 điểm nếu chỉ mô tả. Có thể thay công cụ nếu giải thích và chứng minh chức năng tương đương.

### Kiến thức đã học (60 điểm)

| Mục | Phần thứ nhất | Phần thứ hai |
|---|---|---|
| Nhận dữ liệu theo lô và theo sự kiện | Airflow và Spark chạy hai cỡ dữ liệu. Xóa một phân vùng thử, chạy bù hai lần, so số dòng, khóa, tổng và thời gian. Ngày khác giữ nguyên. | Debezium, Kafka và Flink CEP phát hiện [hai lần hết chỗ](#bao-cao). Thử tin trùng, tin trễ, tin quá trễ cần đối soát và lần đặt thành công xen giữa. Lưu chuỗi chuyển nhóm, hủy và số chờ trước và sau phát lại. |
| Kiểm tra chất lượng và truy nguồn dữ liệu | Iceberg lưu lớp gốc, sạch và báo cáo. Giữ lịch sử phòng ban, sự kiện ngày 14 đến sau ngày chuyển nhóm 15 vẫn thuộc nhóm cũ. | Cách ly lô thiếu khóa, chứng minh bản tốt còn nguyên, sửa và chạy lại. Dùng Trino so PostgreSQL với Iceberg cùng thời điểm. Truy nguồn chỉ số qua DataHub. |
| Huấn luyện và so sánh mô hình | Kafka, Flink và Feast Push cập nhật Redis. Đối chiếu lịch sử PostgreSQL ngay trước khi mở phiếu cho 100 ca gồm chuyển nhóm và tin trễ. Thử gửi trùng và chèn thông tin tương lai. | Kubeflow Pipelines và MLflow lưu dữ liệu, phiên bản và kết quả [dự báo thời gian chờ](#du-bao-thoi-gian-cho) trên tập độc lập cho P50, P90 và đối chứng, gồm lỗi từng nhóm, thời gian và chi phí. Báo riêng [phân loại câu hỏi](#phan-loai-cau-hoi) nếu chạy. |
| Vận hành và theo dõi mô hình | FastAPI gọi KServe. Thử tắt mô hình và làm dữ liệu quá cũ. Giữ bằng chứng vẫn tạo được phiếu. Dừng rồi chạy lại tiến trình lập chỉ mục từ hàng đợi, mỗi mã chỉ có một kết quả. Đo thời gian phục hồi. | Evidently phân biệt lô hỏng với thay đổi kéo dài. Chỉ học lại khi đủ nhãn và có suy giảm. Thử giữ bản cũ khi bản mới kém hoặc quá đắt. |
| Tìm tài liệu và trả lời có nguồn | So tìm theo nghĩa trong Qdrant, thêm tìm từ khóa BM25, rồi thêm xếp hạng lại. Đo đúng nguồn, trích dẫn và độ trễ. Thử thu hồi quyền giữa hai lượt. | So hai cấu hình llama.cpp trên cùng máy, tải và giới hạn đầu ra. Đổi một yếu tố, ghi trạng thái bộ nhớ đệm, thời gian đến từ đầu tiên, tốc độ sinh, bộ nhớ và độ đúng. |
| Kiểm soát và kiểm thử tác nhân AI | Ghi phiên bản, quyền và công cụ từng [tác nhân](#quyen-tro-ly). Thử cổng MCP với lượt hợp lệ, ngoài quyền, vượt hạn mức và hai phiên độc lập. | pytest và Langfuse lưu chuỗi gọi đã lọc, kiểm tra nguồn, câu trả lời, vượt hạn mức và chặn bỏ qua Security. Cố tình dẫn sai nguồn để chứng minh bản lỗi bị chặn. Thử gửi lặp. |

### Thực hành (40 điểm)

| Mục | Phần thứ nhất | Phần thứ hai |
|---|---|---|
| Dựng hạ tầng và phân quyền | Docker, Kubernetes, Helm và kho bí mật. Thử quyền tối thiểu với lượt cho phép và từ chối. Kiểm tra khóa giả không lọt vào mã hoặc nhật ký. | Terraform và Ansible dựng, phát hiện và sửa lệch cấu hình, gỡ môi trường cloud. Nạp mô hình từ GCS trên máy sạch ở GCP (S3 nếu đổi môi trường), đối chiếu kết quả, chi phí và tài nguyên còn lại. |
| Kiểm thử, phát hành và quay lui | GitHub Actions thử trước, đúng và sau hạn duyệt, cùng 5, 6 và 7 lần gọi công cụ. Ký gói bằng Cosign, dùng Kyverno chặn gói chưa duyệt hoặc sai chữ ký. | Khi có tải, đưa bản trả giờ cũ dù HTTP 200. Tự quay lui, đo thời gian và số lỗi, kiểm tra lại giờ mới và quyền vừa thu hồi. |
| Theo dõi lỗi và thử tải | Từ cảnh báo Prometheus và Grafana, dùng mã truy vết OpenTelemetry qua Jaeger đến nhật ký đã lọc trong Loki. | Dùng Locust tạo ba mức tải, ghi số bản sao khi KEDA điều chỉnh. Báo cấu hình, dữ liệu gốc, thông lượng, p95, tỷ lệ lỗi, chi phí và quyết định phát hành. |
| Đo hiệu quả và bàn giao đồ án | So OR-Tools và cách cũ theo [bài toán xếp lịch](#xep-lich-ca-dot) ở cả hai mức nguồn lực. Thử riêng suất nhận máy trùng lịch đón An. Báo số người có lịch, còn chờ, phút chờ, thời gian tính và số lần vi phạm ràng buộc cứng. Chỉ chấp nhận 0 vi phạm. | Từ bản Git sạch, chạy lại theo README. Nộp GitHub, sơ đồ, dữ liệu có nguồn, lệnh dựng, kiểm thử, quay lui, gỡ môi trường, bảng minh chứng và video. |

Khi triển khai, mỗi phần cần có công cụ, mã lần chạy, phiên bản mã và dữ liệu, kết quả mong đợi, kết quả thực tế, vị trí nhật ký, chi phí, quyết định giữ hoặc thay phiên bản và mốc video. Ghi cả lần thử thất bại. Phân biệt phần chạy cục bộ, phần chạy trên cloud và phần chưa thử.

**Kịch bản bảo vệ** đi theo câu hỏi của An từ dữ liệu gốc đến câu trả lời. Đổi giờ hẹn, thử mở lịch của Bình, so hai cách xếp lịch, gửi lại phiếu IT rồi cho xem báo cáo. Kết thúc bằng một lần tự phục hồi dưới tải và kiểm tra lại quyền hiện hành.
