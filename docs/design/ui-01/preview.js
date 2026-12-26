// Offline wireframes. The scene selector acts as a fixture picker, never as authorization.
const main = document.querySelector("main");
const picker = document.querySelector("#scene");
const modal = document.querySelector("dialog");
const paths = {
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 2m0 3h.01",
  arrow: "M4 12h16m-6-6 6 6-6 6",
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
  sparkle: "M10 3q1 9 9 9-8 1-9 10-1-9-9-10 8 0 9-9Zm9-2v6m-3-3h6",
};
function icon(name) {
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[name]}"/></svg>`;
}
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
};
const actions = {
  hr: () => explain("Liên hệ phòng Nhân sự",
    "Hãy trả lời email mời nhận việc của phòng Nhân sự để xin thư mời mới hoặc kiểm tra lịch đón. Bạn không cần gửi mã xác minh."),
  reset: () => go("invite"),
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
  const start = `<p>Xác minh email để xem giờ đón, địa điểm và người phụ trách ngày đầu đi làm.</p>
    ${button("code", "Gửi mã xác minh " + icon("arrow"), "primary wide")}
    ${button("help", "Thư mời đã hết hạn?", "wide")}`;
  const help = `<p>Nếu thư mời đã hết hạn hoặc bị thu hồi, hãy trả lời email mời nhận việc của <strong>phòng Nhân sự</strong> để xin liên kết mới.</p>
    <p>Mở liên kết mới trong email để tiếp tục. Không chia sẻ mã xác minh với bất kỳ ai.</p>
    ${button("invite", icon("back") + " Quay lại", "secondary wide")}`;
  const failure = "Mã không hợp lệ hoặc đã hết hạn. Hãy thử lại hoặc yêu cầu mã mới.";
  const entry = `<p role="status">${notice || "Kiểm tra email đã đăng ký và nhập mã gồm 6 chữ số để xem lịch đón."}</p>
    <form id="verify" class="stack" novalidate>
      <label for="otp">Mã xác minh
        <input id="otp" inputmode="numeric" autocomplete="off" maxlength="6" placeholder="······"
          aria-describedby="feedback" aria-invalid="${scene === "expired"}" required>
      </label>
      <p id="feedback" class="error" role="alert">${scene === "expired" ? failure : ""}</p>
      <button class="primary">Xác minh và xem lịch ${icon("arrow")}</button>
    </form>
    <div class="row between">
      ${button("resend", "Gửi lại mã")} ${button("help", "Liên hệ Nhân sự")}
    </div>
    ${button("fill", "Dùng mã mẫu 042715", "hint wide")}`;
  main.className = "container auth";
  main.innerHTML = `<section class="entry card">
    <div class="art"><img alt="" src="campus.svg"></div>
    <article class="stack">
      <div><div class="kicker">Thư mời nhận việc</div><h1>${heading}</h1></div>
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

function go(scene, notice = "") {
  const nav = document.querySelector("nav");
  const tools = document.querySelector("#tools");
  picker.value = scene;
  nav.innerHTML = "";
  tools.innerHTML = button("hr", icon("help") + " Trợ giúp");
  main.className = "container";
  invitation(scene, notice);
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
