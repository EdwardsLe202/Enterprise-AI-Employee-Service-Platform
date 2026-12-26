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
    main.innerHTML = `<div class="page-title">
      <div class="kicker">IT Helpdesk</div>
      <h1>${title}</h1>
    </div>${content}`;
    focusTitle();
  }

  function list() {
    screen("Bàn giao thiết bị", `<section class="card stack">
      <div class="row between">
        <h2 class="row">${icon("calendar")} 04/01/2027</h2>
        <p>Hà Nội · Quầy IT tầng 2</p>
      </div>
      <ul class="bookings">
        ${bookings.map((b, index) => `<li>
          <div><small>Giờ hẹn</small><h3>${b.time}</h3></div>
          <div><small>Người nhận</small><h3>${b.name}</h3></div>
          <div><small>Mã hẹn</small><h3>${b.code}</h3></div>
          <div><small>Mã máy</small><h3>${b.tag}</h3></div>
          ${completed.has(b.code) ? `<strong class="row">${icon("check")} Đã bàn giao</strong>` :
            `<button class="secondary" data-index="${index}" aria-label="Kiểm tra máy của ${b.name}">Kiểm tra ${icon("arrow")}</button>`}
        </li>`).join("")}
      </ul>
    </section>`);
    for (const trigger of main.querySelectorAll("[data-index]")) {
      trigger.onclick = () => verify(bookings[Number(trigger.dataset.index)]);
    }
  }

  function verify(b) {
    screen("Đối chiếu thiết bị", `<div class="columns">
      <form id="match" class="card stack">
        <h2>Kiểm tra tại quầy</h2>
        <label>Mã hẹn người nhận cung cấp
          <input name="booking" autocomplete="off" required aria-describedby="match-error">
        </label>
        <label>Mã trên tem máy tính
          <input name="asset" autocomplete="off" required aria-describedby="match-error">
        </label>
        <label class="row"><input type="checkbox" name="recipient" required>
          Tôi đã đối chiếu người nhận là ${b.name}.</label>
        <p role="alert" class="error" id="match-error"></p>
        <button class="primary">Xem lại thông tin ${icon("arrow")}</button>
        <button type="button" id="cancel">Quay lại danh sách</button>
      </form>
      <section class="card stack">
        <h2 class="row">${icon("laptop")} Máy đã giữ</h2>
        <dl class="facts">
          <dt>Người nhận</dt><dd>${b.name}</dd>
          <dt>Giờ hẹn</dt><dd>${b.time} · 04/01</dd>
          <dt>Mã hẹn</dt><dd>${b.code}</dd>
          <dt>Mã máy</dt><dd>${b.tag}</dd>
        </dl>
        <p>Nếu thông tin không khớp, hãy dừng bàn giao và kiểm tra lại lịch hẹn.</p>
      </section>
    </div>`);
    document.querySelector("#cancel").onclick = list;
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
      <p>Bàn giao máy <strong>${b.tag}</strong> cho <strong>${b.name}</strong> theo mã
        hẹn <strong>${b.code}</strong> lúc ${b.time}. Thao tác này sẽ hoàn tất việc nhận máy.</p>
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
      document.querySelector("#list").onclick = list;
    };
  }

  if (scene === "denied") {
    screen("Không có quyền bàn giao", `<section class="card stack">
      <p>Hãy liên hệ quản trị viên IT để kiểm tra quyền tại văn phòng này.</p>
      <div>${button("reset", "Đăng xuất", "secondary")}</div>
    </section>`);
  } else list();
}
