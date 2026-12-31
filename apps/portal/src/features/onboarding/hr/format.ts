export const meetingNames = { WELCOME: "Đón nhân viên", ORIENTATION: "Định hướng" };

export function search(value: string) {
  return value.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replaceAll("đ", "d").trim();
}

export function day(value: string) {
  return value.slice(0, 10).split("-").reverse().join("/");
}
