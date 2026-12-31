// Always display appointment dates in the employee's office, including overnight meetings.
export function officeTime(zone: string) {
  const date = new Intl.DateTimeFormat("vi-VN", {
    timeZone: zone,
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });
  const time = new Intl.DateTimeFormat("vi-VN", {
    timeZone: zone,
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  });
  function stamp(value: string) {
    const at = new Date(value);
    return `${date.format(at)} · ${time.format(at)}`;
  }
  function interval(start: string, end: string) {
    const overnight = date.format(new Date(start)) !== date.format(new Date(end));
    return `${stamp(start)} – ${overnight ? stamp(end) : time.format(new Date(end))}`;
  }
  return { stamp, interval };
}
