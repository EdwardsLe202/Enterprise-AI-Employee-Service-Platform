// Independent milestone 2 fixtures. Viewing An's schedule never reserves a laptop.
const bookings = [
  { name: "An", time: "09:30", code: "HN-241", tag: "LT-014" },
  { name: "Bình", time: "10:30", code: "HN-242", tag: "LT-041" },
];

function handover(scene) {
  const completed = new Set();
  document.querySelector("#tools").innerHTML = `<span class="avatar">IT</span>
    ${button("reset", icon("exit") + " Đăng xuất")}`;

  function screen(title, content) {
    main.innerHTML = `<div class="page-title"><h1>${title}</h1></div>${content}`;
    focusTitle();
  }

  function list(previous) {
    screen("Bàn giao thiết bị", `<section class="desk">
      <div class="row between scope">
        <h2 class="row">${icon("calendar")} 04/01/2027</h2>
        <p class="row">${icon("pin")} Hà Nội · Quầy IT tầng 2</p>
      </div>
      <div class="booking-row headings" aria-hidden="true">
        <span>Giờ hẹn</span><span>Người nhận</span><span>Mã hẹn</span>
        <span>Mã máy</span><span>Trạng thái</span>
      </div>
      <ul class="bookings">
        ${bookings.map((b, index) => `<li class="booking-row">
          <div><small>Giờ hẹn</small><strong>${b.time}</strong></div>
          <div><small>Người nhận</small><strong>${b.name}</strong></div>
          <div><small>Mã hẹn</small><span>${b.code}</span></div>
          <div><small>Mã máy</small><span>${b.tag}</span></div>
          ${completed.has(b.code) ? `<strong class="row done">${icon("check")} Đã bàn giao</strong>` :
            `<span class="pending">Chờ bàn giao</span>
             <button class="secondary" data-index="${index}" aria-label="Kiểm tra máy của ${b.name}">Kiểm tra</button>`}
        </li>`).join("")}
      </ul>
    </section>`);
    if (previous) main.querySelector(`[data-index="${bookings.indexOf(previous)}"]`).focus();
    for (const trigger of main.querySelectorAll("[data-index]")) {
      trigger.onclick = () => verify(bookings[Number(trigger.dataset.index)]);
    }
  }

  function verify(b) {
    screen("Đối chiếu thiết bị", `<div class="check-device">
      <section class="reservation">
        <h2 class="row">${icon("laptop")} Máy đã giữ</h2>
        <dl class="facts">
          <dt>Người nhận</dt><dd>${b.name}</dd>
          <dt>Giờ hẹn</dt><dd>${b.time} · 04/01</dd>
          <dt>Mã hẹn</dt><dd>${b.code}</dd>
          <dt>Mã máy</dt><dd>${b.tag}</dd>
        </dl>
      </section>
      <form id="match" class="stack">
        <h2>Kiểm tra tại quầy</h2>
        <p>Nếu thông tin không khớp, hãy dừng bàn giao và kiểm tra lại lịch hẹn.</p>
        <label>Mã hẹn người nhận cung cấp
          <input name="booking" autocomplete="off" required aria-describedby="match-error">
        </label>
        <label>Mã trên tem máy tính
          <input name="asset" autocomplete="off" required aria-describedby="match-error">
        </label>
        <label class="row"><input type="checkbox" name="recipient" required>
          Tôi đã đối chiếu người nhận là ${b.name}.</label>
        <p role="alert" class="error" id="match-error"></p>
        <button class="primary">Xem lại thông tin</button>
        <button type="button" id="cancel">Quay lại danh sách</button>
      </form>
    </div>`);
    document.querySelector("#cancel").onclick = () => list(b);
    const form = main.querySelector("form");
    const feedback = document.querySelector("#match-error");
    form.oninput = event => {
      event.target.removeAttribute("aria-invalid");
      feedback.textContent = "";
    };
    form.onsubmit = event => {
      event.preventDefault();
      for (const [name, expected, message] of [
        ["booking", b.code, "Mã hẹn không khớp. Kiểm tra lại mã của người nhận."],
        ["asset", b.tag, "Mã máy không khớp. Kiểm tra lại tem trên thiết bị."],
      ]) {
        const field = form.elements[name];
        if (field.value.trim().toUpperCase() !== expected) {
          field.setAttribute("aria-invalid", "true");
          feedback.textContent = message;
          field.focus();
          return;
        }
      }
      review(b);
    };
  }

  function review(b) {
    modal.innerHTML = `<h2 id="dialog-title">Xác nhận bàn giao?</h2>
      <p>Giao máy <strong>${b.tag}</strong> cho <strong>${b.name}</strong> theo mã hẹn <strong>${b.code}</strong> lúc ${b.time} ngày 04/01/2027.</p>
      <p class="effect">Sau khi xác nhận, máy sẽ được ghi nhận dưới tên ${b.name} và lịch hẹn sẽ hoàn tất.</p>
      <form method="dialog" class="stack">
        <button autofocus class="secondary">Quay lại kiểm tra</button>
        <button type="button" id="commit" class="primary">Xác nhận bàn giao</button>
      </form>`;
    modal.showModal();
    document.querySelector("#commit").onclick = event => {
      event.currentTarget.disabled = true;
      modal.close();
      if (scene === "conflict") {
        screen("Lịch hẹn đã thay đổi", `<section class="card stack">
          <p>Chưa bàn giao máy. Tải lại danh sách và đối chiếu từ đầu.</p>
          <div>${button("it", icon("redo") + " Tải lại danh sách", "primary")}</div>
        </section>`);
        return;
      }
      completed.add(b.code);
      screen("Đã bàn giao thiết bị", `<section class="card stack">
        <h2 class="row">${icon("check")} ${b.tag} · ${b.name}</h2>
        <p>Mã hẹn ${b.code} · Đã nhận lúc ${b.time} ngày 04/01/2027.</p>
        <p>Đã cập nhật người giữ máy và hoàn tất việc nhận máy trong bản mẫu.</p>
        <div><button id="list" class="primary">Về danh sách</button></div>
      </section>`);
      document.querySelector("#list").onclick = () => list();
    };
  }

  if (scene === "denied") {
    screen("Không có quyền bàn giao", `<section class="card stack">
      <p>Hãy liên hệ quản trị viên IT để kiểm tra quyền tại văn phòng này.</p>
      <div>${button("reset", "Đăng xuất", "secondary")}</div>
    </section>`);
  } else list();
}
