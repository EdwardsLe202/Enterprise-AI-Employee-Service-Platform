import { CircleAlert, CalendarOff, LoaderCircle, LockKeyhole } from "lucide-react";
import { Button } from "../ui/button";

export type FeedbackProps = { message: string } & (
  | { state: "loading" | "empty" | "denied" }
  | { state: "error"; onRetry: () => void }
);

const indicators = {
  loading: [LoaderCircle, "text-info motion-safe:animate-spin"],
  empty: [CalendarOff, "text-muted"],
  denied: [LockKeyhole, "text-warning"],
  error: [CircleAlert, "text-error"],
} as const;

export function Feedback(props: FeedbackProps) {
  const [Icon, color] = indicators[props.state];
  return (
    <div className="grid justify-items-center gap-4 p-6 text-center">
      <div className="grid justify-items-center gap-3" role={props.state === "error" ? "alert" : "status"}>
        <Icon aria-hidden="true" className={color} />
        <p>{props.message}</p>
      </div>
      {props.state === "error" && <Button onClick={props.onRetry}>Thử lại</Button>}
    </div>
  );
}
