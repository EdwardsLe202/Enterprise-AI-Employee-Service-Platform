import type { Appointment } from "@/components/shared/schedule-card";

export const sample = {
  name: "An",
  updated: "20:00 · 03/01/2027",
  appointment: {
    date: "Thứ Hai, 4 tháng 1 năm 2027",
    time: "09:00 – 09:30",
    location: "Sảnh lễ tân tầng 1",
    office: "Văn phòng Hà Nội",
    host: "Chị Hà",
    role: "Quản lý trực tiếp",
  } satisfies Appointment,
  task: { title: "Đón nhân viên mới", detail: "Chị Hà phụ trách · 09:00", status: "Chưa hoàn thành" },
  questions: [
    ["Đến nơi, mình cần gặp ai?", "Bạn đến quầy lễ tân tầng 1 và báo có lịch hẹn với chị Hà."],
    ["Nếu đến muộn thì sao?", "Hãy báo cho phòng Nhân sự qua email mời nhận việc để điều chỉnh giờ đón."],
    ["Mình nhận máy tính ở đâu?", "Chưa có thông tin về điểm nhận máy. Bạn có thể hỏi người đón khi đến nơi."],
  ],
};
