import { useState } from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useWorkspace } from "@/features/auth/workspace-context";
import { defaults, formSchema, readDraft, type FormValues, type Validated } from "./validation";
import type { Draft, Revision } from "./types";

export function useDraft(current?: Revision) {
  const { today } = useWorkspace();
  const form = useForm<FormValues, unknown, Validated>({
    resolver: zodResolver(formSchema), defaultValues: defaults(today, current),
  });
  const rows = useFieldArray({ control: form.control, name: "rows" });
  const [file, setFile] = useState<File>();
  const [errors, setErrors] = useState<string[]>([]);
  const [reading, setReading] = useState(false);

  async function select(files: File[]) {
    if (!files.length || reading) return;
    setFile(undefined);
    rows.replace([]);
    setErrors([]);
    if (files.length > 100 || files.reduce((sum, f) => sum + f.size, 0) > 20 * 1024 * 1024) {
      setErrors(["Tối đa 100 tệp và 20 MiB mỗi lần nhập."]);
      return;
    }
    setReading(true);
    const accepted: Draft[] = [];
    const rejected: string[] = [];
    for (const input of files) {
      try {
        const draft = await readDraft(input);
        // A new revision keeps the document identity, even if its heading is different.
        if (current) {
          draft.code = current.code;
          draft.title = current.title;
          setFile(input);
        }
        accepted.push(draft);
      } catch (error) {
        rejected.push(input.name + " · " + (error instanceof Error ? error.message : "Lỗi đọc tệp."));
      }
    }
    rows.replace(accepted);
    setErrors(rejected);
    setReading(false);
  }

  return { form, rows, file, errors, reading, select };
}
