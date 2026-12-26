import { CalendarDays, MapPin, UserRound } from "lucide-react";
import { Card } from "../ui/card";
import { Feedback, type FeedbackProps } from "./feedback";

export type Appointment = {
  date: string;
  time: string;
  location: string;
  office: string;
  host: string;
  role: string;
};

type ScheduleCardProps = {
  title: string;
  bannerClassName?: string;
} & (FeedbackProps | { state: "ready"; appointment: Appointment });

export function ScheduleCard(props: ScheduleCardProps) {
  if (props.state !== "ready") {
    return <Card aria-label={props.title}><Feedback {...props} /></Card>;
  }

  const { date, time, location, office, host, role } = props.appointment;
  return (
    <Card aria-label={props.title} className="overflow-hidden">
      <div className={props.bannerClassName}>
        <div className="grid gap-3 bg-info/5 p-5 sm:p-7">
          <h2 className="flex items-center gap-2 text-label">
            <CalendarDays aria-hidden="true" size={19} /> {props.title}
          </h2>
          <p className="text-[clamp(1.65rem,7.8vw,2.625rem)] leading-tight font-semibold tracking-tight tabular-nums">
            {time}
          </p>
          <p className="text-caption sm:text-body">{date}</p>
        </div>
      </div>
      <dl className="grid gap-6 p-5 sm:p-7 md:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
        {([
          [MapPin, "Địa điểm", location, office],
          [UserRound, "Người đón bạn", host, role],
        ] as const).map(([Icon, label, value, description]) => (
          <div key={label} className="relative pl-13">
            <dt className="text-caption text-muted">
              <span className="absolute top-0 left-0 grid size-10 place-items-center rounded-xl bg-info/10 text-info">
                <Icon aria-hidden="true" size={20} />
              </span>
              {label}
            </dt>
            <dd className="mt-1 font-semibold">{value}</dd>
            <dd className="text-caption text-muted">{description}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}
