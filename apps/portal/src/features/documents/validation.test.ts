// @vitest-environment node
import { describe, expect, it } from "vitest";
import { defaults, formSchema, readDraft } from "./validation";
import { audienceNames, eventDate, period } from "./format";

const scope = {
  valid_from_date: "2027-01-01", valid_to_date: "2027-02-01",
  audiences: [{ office_id: "hn", audience_code: "EMPLOYEE" as const }],
};

describe("HR draft inputs", () => {
  it("preserves the original Markdown and suggests editable Vietnamese file metadata", async () => {
    const markdown = "# Quy định\n\n<script>not executable</script>\r\n";
    expect(await readDraft(new File([markdown], "Đào tạo.md"))).toEqual({
      code: "DAO-TAO", title: "Quy định", filename: "Đào tạo.md", markdown,
    });
  });

  it.each([["%PDF-1.7", "Thuế.pdf"], ["PK\x03\x04", "Thuế.docx"]])("keeps original binary bytes for %s", async (signature, name) => {
    const file = new File([signature], name);
    const row = await readDraft(file);
    expect(row.file).toBe(file);
    expect(row.title).toBe("Thuế");
    expect(row.markdown).toBe("");
  });

  it.each([
    new File(["%PDF-", new Uint8Array(10 * 1024 * 1024)], "large.pdf"),
    new File(["ok"], "policy.pdf"), new File([" "], "empty.md"),
    new File([new Uint8Array([255])], "broken.md"), new File(["a\0b"], "nul.md"),
    new File(["a".repeat(524289)], "large.md"), new File(["ok"], "../bad.md"),
  ])("rejects invalid file $name", async file => {
    await expect(readDraft(file)).rejects.toThrow();
  });

  it("requires explicit audience choices and an exclusive end after the start", () => {
    expect(formSchema.safeParse(defaults("2027-01-01")).success).toBe(false);
    const values = defaults("2026-01-01", scope);
    expect(formSchema.parse(values)).toEqual({ ...scope, rows: [] });
    expect(formSchema.safeParse({ ...values, valid_to_date: scope.valid_from_date }).success).toBe(false);
    expect(formSchema.safeParse({ ...values, audiences: ["hn:ADMIN"] }).success).toBe(false);
    expect(formSchema.safeParse({ ...values, valid_to_date: "" }).success).toBe(true);
    expect(period(scope)).toBe("Từ 01/01/2027 đến trước 01/02/2027");
    expect(audienceNames(scope, [{ id: "hn", name: "Hà Nội" }])).toEqual(["Hà Nội · Nhân viên"]);
    expect(eventDate("2026-12-31T18:00:00Z", "Asia/Ho_Chi_Minh")).toMatch(/^0?1\/0?1\/(20)?27$/);
  });

  it("prevents a malformed code from being submitted", () => {
    const values = defaults("2027-01-01", scope);
    values.rows.push({ filename: "doc.md", code: "a/b", title: "Quy định", markdown: "text" });
    expect(formSchema.safeParse(values).success).toBe(false);
  });
});
