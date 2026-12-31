import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Search } from "lucide-react";
import { profileSchema, type ProfileValues } from "./schemas";
import type { Command } from "../changes";
import type { Directory } from "../types";
import { Avatar } from "../person";
import { search } from "../format";
import s from "../hr.module.css";

type Props = {
  directory: Directory;
  office: string;
  disabled: boolean;
  save: (command: Command) => void;
};

export function NewProfileForm({ directory, office: initial, disabled, save }: Props) {
  const {
    register,
    handleSubmit,
    watch,
    resetField,
    formState: { errors },
  } = useForm<ProfileValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: { office_id: initial || directory.offices[0]?.id },
  });
  const error = Object.values(errors)[0];
  const office = watch("office_id");
  const [query, setQuery] = useState("");
  const managers = directory.managers.filter(
    (m) => m.office_id === office && search(m.name + " " + m.employee_no).includes(search(query)),
  );
  return (
    <form id="hr-change" onSubmit={handleSubmit((values) => save({ mode: "new", values }))}>
      <fieldset className={s.fields} disabled={disabled}>
        <label>
          Họ và tên
          <input
            {...register("display_name")}
            required
            maxLength={120}
            placeholder="Họ và tên nhân viên"
          />
        </label>
        <div className={s.pair}>
          <label>
            Mã nhân viên
            <input
              {...register("employee_no")}
              required
              maxLength={32}
              pattern="[A-Za-z0-9_\-]+"
              placeholder="VD: EMP003"
            />
          </label>
          <label>
            Ngày nhận việc
            <input
              {...register("start_date")}
              required
              type="date"
              min="1900-01-01"
              max="9998-12-31"
            />
          </label>
        </div>
        <label>
          Văn phòng
          <select
            {...register("office_id", {
              onChange: () => {
                setQuery("");
                resetField("manager_id");
              },
            })}
            required
          >
            {directory.offices.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Phòng ban
          <select {...register("department_id")} required>
            {directory.departments.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name}
              </option>
            ))}
          </select>
        </label>
        <fieldset>
          <legend>Người quản lý trực tiếp</legend>
          <label className={s.find}>
            <Search size={18} />
            <input
              aria-label="Tìm người quản lý"
              type="search"
              value={query}
              onChange={(event) => {
                setQuery(event.target.value);
                resetField("manager_id");
              }}
              placeholder="Tìm theo tên hoặc mã"
            />
          </label>
          <div className={s.options} key={office}>
            {managers.map((m) => (
              <label key={m.id}>
                <input type="radio" required {...register("manager_id")} value={m.id} />
                <Avatar name={m.name} />
                {m.name} <small>{m.employee_no}</small>
              </label>
            ))}
            {!managers.length && <p role="status">Không tìm thấy quản lý tại văn phòng này.</p>}
          </div>
        </fieldset>
      </fieldset>
      {error && <p role="alert">{error.message}</p>}
    </form>
  );
}
