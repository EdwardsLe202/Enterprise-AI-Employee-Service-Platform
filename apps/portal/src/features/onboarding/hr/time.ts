// Preserve office wall time even when the browser runs in a different time zone.
export function localTime(instant: string, timeZone: string) {
  return new Intl.DateTimeFormat("sv-SE", {
    timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  })
    .format(new Date(instant))
    .replace(" ", "T");
}

export function instant(wall: string, zone: string) {
  const target = Date.parse(wall + ":00Z");
  let guess = target;
  for (let i = 0; i < 3; i++) {
    const shown = localTime(new Date(guess).toISOString(), zone);
    if (shown === wall) return new Date(guess).toISOString();
    guess += target - Date.parse(shown + ":00Z");
  }
  throw new Error("Giờ này không tồn tại tại văn phòng. Hãy chọn giờ khác.");
}
