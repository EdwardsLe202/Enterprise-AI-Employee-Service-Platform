// Offline wireframes. The scene selector acts as a fixture picker, never as authorization.
const main = document.querySelector("main");
const picker = document.querySelector("#scene");
const modal = document.querySelector("dialog");
const paths = {
  moon: "M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4",
  mail: "M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2M3 6l9 7 9-7",
  arrow: "M4 12h16m-6-6 6 6-6 6",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 2m0 3h.01",
  next: "m9 6 6 6-6 6",
  back: "M20 12H4m6-6-6 6 6 6",
  redo: "M21 11a9 9 0 1 0-2 7M21 4v7h-7",
  calendar: "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2M7 3v4m10-4v4M3 10h18M8 14h1m5 0h1m-7 3h1",
  pin: "M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  person: "M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 6 0 0 1 16 0v2",
  chat: "M21 12a9 9 0 0 1-13 8l-6 1 2-5a9 9 0 1 1 17-4M8 10h8m-8 4h5",
  book: "M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
  list: "M10 6h11M3 6l1.5 1.5L7 4m3 9h11M3 13l1.5 1.5L7 11m3 9h11M3 20h3",
  laptop: "M4 17V5h16v12M2 17h20l-1 3H3z",
  check: "M4 12l5 5L20 6",
  exit: "M10 3H4v18h6m-1-9h12m-5-5 5 5-5 5",
  headset: "M3 13v-2a9 9 0 0 1 18 0v5a5 5 0 0 1-5 5h-4M3 11h4v7H5q-2 0-2-2zM21 11h-4v7h3",
};
function icon(name) {
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[name]}"/></svg>`;
}
// A theme change must never restart a fixture or clear the active form.
const theme = document.querySelector("#theme");
function setTheme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  theme.setAttribute("aria-pressed", String(dark));
  theme.title = dark ? "Chuyển sang giao diện sáng" : "Chuyển sang giao diện tối";
  theme.innerHTML = icon(dark ? "sun" : "moon");
}
setTheme(new URLSearchParams(location.search).get("theme") === "dark");
theme.onclick = () => setTheme(document.documentElement.dataset.theme !== "dark");

function button(action, label, style = "") {
  return `<button type="button" class="${style}" data-action="${action}">${label}</button>`;
}
function explain(title, message) {
  modal.innerHTML = `<h2 id="dialog-title">${title}</h2><p>${message}</p>
    <form method="dialog"><button class="primary wide">Đóng</button></form>`;
  modal.showModal();
}

const scenes = {
  invite: "An · Mở thư mời",
  code: "An · Nhập mã",
  expired: "An · Mã hết hạn",
  help: "An · Thư mời hết hạn",
  schedule: "An · Lịch đón",
  empty: "An · Lịch trống",
  unavailable: "An · Lỗi tải lịch",
  chat: "An · Hỏi đáp",
  missing: "An · Thiếu tài liệu",
  revoked: "An · Nguồn bị thu hồi",
  it: "IT · Bàn giao thiết bị",
  conflict: "IT · Lịch đã thay đổi",
  denied: "IT · Thiếu quyền",
};
const actions = {
  hr: () => explain("Liên hệ phòng Nhân sự",
    "Hãy trả lời email mời nhận việc của phòng Nhân sự để xin thư mời mới hoặc kiểm tra lịch đón. Bạn không cần gửi mã xác minh."),
  reset: () => go("invite"),
  refresh: () => go("schedule", "Đã làm mới · 20:01 · 03/01/2027"),
  both: () => go("chat", "both"),
  welcome: () => go("chat", "welcome"),
  pickup: () => go("chat", "pickup"),
  guide: () => {
    explain("Hướng dẫn nhận máy", "Bản 2 · Mục 1 — Khi đến nhận máy, hãy xuất trình mã hẹn tại quầy IT tầng 2. Bạn chưa cần có email công ty.");
  },
  resend: () => go("code", "Hãy kiểm tra email và dùng mã mới nhất."),
  fill: () => {
    const input = document.querySelector("#otp");
    input.value = "042715";
    input.dispatchEvent(new Event("input"));
    input.focus();
  },
};

function invitation(scene, notice) {
  const heading = scene === "invite" ? "Chào mừng bạn!" :
    scene === "help" ? "Cần thư mời mới?" : "Nhập mã xác minh";
  const start = `<p>Xác minh email để xem giờ hẹn, địa điểm và người sẽ đón bạn trong ngày đầu đi làm.</p>
    ${button("code", "Gửi mã xác minh " + icon("arrow"), "primary wide")}
    ${button("help", "Thư mời đã hết hạn?", "wide")}`;
  const help = `<p>Nếu thư mời đã hết hạn hoặc bị thu hồi, hãy trả lời email mời nhận việc của <strong>phòng Nhân sự</strong> để xin liên kết mới.</p>
    <p>Mở liên kết mới trong email để tiếp tục. Không chia sẻ mã xác minh với bất kỳ ai.</p>
    ${button("invite", icon("back") + " Quay lại", "secondary wide")}`;
  const failure = "Mã không hợp lệ hoặc đã hết hạn. Hãy thử lại hoặc yêu cầu mã mới.";
  const entry = `<p role="status">${notice || "Nhập 6 chữ số trong email xác minh để xem lịch đón của bạn."}</p>
    <form id="verify" class="stack" novalidate>
      <label for="otp">Mã xác minh
        <input id="otp" inputmode="numeric" autocomplete="off" maxlength="6" placeholder="– – – – – –"
          aria-describedby="feedback" aria-invalid="${scene === "expired"}" required>
      </label>
      <p id="feedback" class="error" role="alert">${scene === "expired" ? failure : ""}</p>
      <button class="primary">Xác minh và xem lịch</button>
    </form>
    <div class="row between">
      ${button("resend", "Gửi lại mã")} ${button("help", "Liên hệ Nhân sự")}
    </div>
    ${button("fill", "Dùng mã mẫu · 042715", "hint wide")}`;
  main.className = "container auth";
  main.innerHTML = `<section class="entry">
    <article class="stack">
      ${scene === "invite" ? '<img class="letter" src="letter.svg" width="100" height="88" alt="">' : ""}
      ${scene === "code" || scene === "expired" ? button("invite", icon("back") + " Thư mời nhận việc", "return") : ""}
      <h1>${heading}</h1>
      ${scene === "invite" ? start : scene === "help" ? help : entry}
    </article>
  </section>`;
  const form = document.querySelector("#verify");
  if (!form) return;
  const field = form.querySelector("input");
  const feedback = form.querySelector("#feedback");
  field.oninput = () => {
    feedback.textContent = "";
    field.setAttribute("aria-invalid", "false");
  };
  form.onsubmit = event => {
    event.preventDefault();
    if (field.value === "042715") return go("schedule");
    feedback.textContent = failure;
    field.setAttribute("aria-invalid", "true");
    field.select();
    field.focus();
  };
}

const questions = {
  both: "Mai mình đến lúc mấy giờ và nhận máy tính ở đâu?",
  welcome: "Ai sẽ đón mình vào ngày đầu tiên?",
  pickup: "Mình cần mang gì khi nhận máy tính?",
};

function employeeHeader(current) {
  const nav = document.querySelector("nav");
  nav.innerHTML = button("schedule", icon("calendar") + " Lịch đón") +
    button("chat", icon("chat") + " Hỏi đáp");
  nav.querySelector(`[data-action="${current}"]`).setAttribute("aria-current", "page");
  document.querySelector("#tools").innerHTML = `<span class="avatar">An</span>
    ${button("reset", icon("exit") + " Đăng xuất")}`;
}

function prompts(title, current) {
  return `<section class="stack prompts">
    <h2 class="row">${icon("chat")} ${title}</h2>
    ${Object.entries(questions).filter(([id]) => id !== current).map(([id, label]) =>
      button(id, label + icon("next"), "suggestion")).join("")}
  </section>`;
}

function schedule(scene, notice) {
  employeeHeader("schedule");
  const ready = scene === "schedule";
  const empty = scene === "empty";
  const meeting = `<section class="meeting card">
      <div class="appointment">
        <h2 class="row">${icon("calendar")} Lịch đón của bạn</h2>
        <div class="time">09:00 – 09:30</div>
        <div>Thứ Hai, 4 tháng 1 năm 2027</div>
      </div>
      <div class="details">
        <div class="row">${icon("pin")}
          <div><small>Địa điểm</small><h3>Sảnh lễ tân tầng 1</h3><p>Văn phòng Hà Nội</p></div>
        </div>
        <div class="row">${icon("person")}
          <div><small>Người đón bạn</small><h3>Chị Hà</h3><p>Quản lý trực tiếp</p></div>
        </div>
      </div>
    </section>
    <section class="tasks">
      <h2>Việc trong ngày</h2>
      <div class="row between task">
        <div class="row">${icon("list")}
          <div><strong>Đón nhân viên mới</strong><p>Chị Hà phụ trách · 09:00</p></div>
        </div>
        <span class="pending">Chưa hoàn thành</span>
      </div>
    </section>`;
  const recovery = `<section class="stack card">
      <span class="badge">${icon(empty ? "calendar" : "redo")}</span>
      <h2>${empty ? "Chưa có lịch đón" : "Không tải được lịch"}</h2>
      <p>${empty ? "Bạn chưa có cuộc hẹn nào vào ngày này. Hãy liên hệ phòng Nhân sự nếu bạn đang chờ lịch đón."
        : "Chưa thể kiểm tra giờ đón của bạn. Hãy thử lại khi có kết nối hoặc liên hệ phòng Nhân sự."}</p>
      <div class="row between">
        ${button("refresh", icon("redo") + (empty ? " Làm mới" : " Thử lại"), "primary")}
        ${button("hr", "Liên hệ Nhân sự")}
      </div>
    </section>`;
  main.innerHTML = `<div class="page-title row between">
      <h1>Xin chào, An!</h1>
      ${ready ? `<div class="row update">
        <small role="status">${notice || "Cập nhật lúc 20:00 · 03/01/2027"}</small>
        ${button("refresh", icon("redo") + " Làm mới")}
      </div>` : "<p>Thứ Hai, 4 tháng 1 năm 2027 · Hà Nội</p>"}
    </div>
    <div class="columns">
      <div class="stack">${ready ? meeting : recovery}</div>
      <div class="stack">
        ${ready ? prompts("Hỏi trợ lý") : ""}
        <section class="stack support">
          <h2 class="row">${icon("headset")} Hỗ trợ từ Nhân sự</h2>
          <p>Nếu lịch đón cần điều chỉnh, hãy báo cho phòng Nhân sự.</p>
          ${button("hr", icon("mail") + " Liên hệ Nhân sự", "secondary")}
        </section>
      </div>
    </div>`;
}

function chat(scene, question = questions.both, intent = "both", removed = false) {
  employeeHeader("chat");
  actions.openGuide = () => {
    if (scene !== "revoked") return actions.guide();
    chat(scene, question, intent, true);
    main.querySelector(".answer:last-child button").focus();
  };
  actions.retryGuide = () => {
    picker.value = "chat";
    chat("chat", question, intent);
    main.querySelector(".answer:last-child button").focus();
  };
  const wantsTime = intent === "both" || intent === "welcome";
  const wantsGuide = intent === "both" || intent === "pickup";
  const time = `<section class="answer">
    <h3>Giờ đón</h3>
    <p>Chị Hà sẽ đón bạn lúc <strong>09:00 ngày 04/01/2027</strong> tại sảnh lễ tân tầng 1, văn phòng Hà Nội.</p>
    ${button("schedule", icon("calendar") + " Lịch đón của tôi", "cite")}
  </section>`;
  const guide = `<section class="answer">
    <h3>Nhận máy tính</h3>
    <p>Khi đã có lịch nhận máy, bạn hãy đến <strong>quầy IT tầng 2</strong> và xuất trình mã hẹn.</p>
    ${button("openGuide", icon("book") + " Nhận máy · Bản 2, mục 1", "cite")}
  </section>`;
  const missing = `<section class="answer">
    <h3>${removed ? "Tài liệu đã bị thu hồi" : "Hướng dẫn chưa khả dụng"}</h3>
    <p>Chưa xác minh được cách nhận máy. Hãy hỏi phòng Nhân sự để được hỗ trợ.</p>
    <div class="row between">${removed ? "" : button("retryGuide", icon("redo") + " Thử lại", "secondary")}
      ${button("hr", "Liên hệ Nhân sự")}</div>
  </section>`;
  main.innerHTML = `<div class="page-title"><h1>Hỏi đáp</h1></div>
    <div class="columns">
      <section class="stack conversation">
        <div class="bubble" dir="auto"></div>
        <h2 class="row">${icon("chat")} Trợ lý nhân viên</h2>
        <div role="status" class="stack">
          ${wantsTime ? time : ""}
          ${wantsGuide ? (scene === "missing" || removed ? missing : guide) : ""}
          ${intent === "unknown" ? "<p>Bản mẫu chưa có câu trả lời này. Hãy thử “Ai đón mình?” hoặc chọn một câu hỏi gợi ý.</p>" : ""}
        </div>
        <form class="composer">
          <textarea aria-label="Câu hỏi" rows="1" placeholder="Hỏi về ngày đầu đi làm…" required></textarea>
          <button class="primary" aria-label="Gửi câu hỏi">${icon("arrow")}</button>
        </form>
      </section>
      ${prompts("Câu hỏi gợi ý", intent)}
    </div>`;
  // Questions are local to this screen. Never insert user text as markup.
  main.querySelector(".bubble").textContent = question;
  const input = main.querySelector("textarea");
  const form = main.querySelector(".composer");
  form.onsubmit = event => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return input.focus();
    const welcome = /đón|lịch|mấy giờ|giờ đến|đến lúc/i.test(message);
    const pickup = /máy|laptop|thiết bị/i.test(message);
    const topic = welcome && pickup ? "both" : welcome ? "welcome" : pickup ? "pickup" : "unknown";
    chat(scene, message, topic, removed);
    main.querySelector("textarea").focus();
  };
  input.onkeydown = event => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      form.requestSubmit();
    }
  };
}

function go(scene, notice = "") {
  const nav = document.querySelector("nav");
  const tools = document.querySelector("#tools");
  picker.value = scene;
  nav.innerHTML = "";
  tools.innerHTML = button("hr", icon("help") + " Trợ giúp");
  main.className = "container";
  delete actions.openGuide;
  delete actions.retryGuide;
  if (["schedule", "empty", "unavailable"].includes(scene)) schedule(scene, notice);
  else if (["chat", "missing", "revoked"].includes(scene)) chat(scene, questions[notice], notice || "both");
  else if (["it", "conflict", "denied"].includes(scene)) return handover(scene);
  else invitation(scene, notice);
  focusTitle();
}

function focusTitle() {
  const title = main.querySelector("h1");
  title.tabIndex = -1;
  title.focus({ preventScroll: true });
  window.scrollTo(0, 0);
  document.title = title.textContent + " · UI-01";
}

document.addEventListener("click", event => {
  const trigger = event.target.closest("[data-action]");
  if (!trigger) return;
  const action = trigger.dataset.action;
  if (Object.hasOwn(actions, action)) actions[action]();
  else if (Object.hasOwn(scenes, action)) go(action);
});
picker.onchange = () => go(picker.value);
for (const [id, name] of Object.entries(scenes)) picker.add(new Option(name, id));
const initial = location.hash.slice(1);
go(Object.hasOwn(scenes, initial) ? initial : "invite");
