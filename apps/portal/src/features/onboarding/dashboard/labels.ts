const labels: Record<string, string> = {
  "First-floor reception": "Sảnh lễ tân tầng 1",
  "Meeting room B": "Phòng họp B",
  "Main lobby": "Sảnh chính",
  "Hanoi": "Hà Nội",
  "Ho Chi Minh City": "TP. Hồ Chí Minh",
  "Welcome the new employee": "Đón nhân viên mới",
  LINE_MANAGER: "Quản lý trực tiếp",
  EMPLOYEE: "Nhân viên",
  HR_OPERATIONS: "Nhân sự",
  IT_HELPDESK: "Hỗ trợ IT",
  SECURITY: "An ninh",
};

export function translate(value: string) {
  return labels[value] ?? value;
}
