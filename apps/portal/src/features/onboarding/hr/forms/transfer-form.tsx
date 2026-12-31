import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { transferSchema } from "./schemas";
import type { Command } from "../changes";
import type { Detail, Directory } from "../types";
import s from "../hr.module.css";

type Props = {
  row: Detail;
  directory: Directory;
  disabled: boolean;
  save: (command: Command) => void;
};

export function TransferForm({ row, directory, disabled, save }: Props) {
  const managers = directory.managers.filter(
    (m) => m.office_id === row.office_id && m.id !== row.manager_id && m.id !== row.id,
  );
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(transferSchema(row.timezone)),
    defaultValues: { manager_id: "", department_id: row.department_id ?? "", effective: "" },
  });

  return (
    <form
      id="hr-change"
      onSubmit={handleSubmit((values) =>
        save({
          mode: "transfer",
          employeeId: row.id,
          values: { ...values, version: row.version },
        }),
      )}
    >
      <fieldset className={s.fields} disabled={disabled}>
        <p>
          Phân công gần nhất: {row.manager ?? "Chưa có"}. Khi thay đổi có hiệu lực, quản lý cũ sẽ
          mất quyền xem hồ sơ và công việc của nhân viên này.
        </p>
        <label>
          Quản lý mới
          <select required {...register("manager_id")}>
            <option value="">Chọn quản lý</option>
            {managers.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name} · {m.employee_no}
              </option>
            ))}
          </select>
        </label>
        {!managers.length && <p role="status">Văn phòng này chưa có quản lý khác.</p>}
        <label>
          Phòng ban
          <select required {...register("department_id")}>
            {directory.departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Thời điểm hiệu lực
          <input
            type="datetime-local"
            aria-describedby="transfer-hint"
            {...register("effective")}
          />
        </label>
        <p id="transfer-hint">
          Giờ văn phòng {row.office} · {row.timezone}. Để trống để đổi ngay. Nếu đã có phân công
          trong tương lai, chọn thời điểm sau lần đó.
        </p>
        {errors.effective && <p role="alert">{errors.effective.message}</p>}
      </fieldset>
    </form>
  );
}
