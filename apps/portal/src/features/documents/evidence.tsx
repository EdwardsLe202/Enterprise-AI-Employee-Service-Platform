import type { Preview } from "./types";
import { evidenceSchema } from "./validation";

export function Evidence({ row }: { row: Preview }) {
  const proof = evidenceSchema.safeParse(row.evidence).data;
  const references = Object.entries(proof?.rules ?? {});
  const prefix = row.code + "/" + row.revision + "/";
  const clauses = new Set([...row.faqs.map(faq => faq.clause),
    ...references.filter(([key]) => key.startsWith(prefix)).map(([key]) => key.slice(prefix.length))]);

  return <div className="grid min-w-0 gap-4">
    {proof?.changes && <div className="rounded-lg bg-page p-4"><b>Điều chỉnh cho doanh nghiệp</b>
      <p className="mt-1">{proof.changes.adaptation}</p></div>}
    {!clauses.size && <p>Chưa có liên kết giữa điều khoản, nguồn và FAQ.</p>}
    {Array.from(clauses).sort((a, b) => a.localeCompare(b, "vi", { numeric: true })).map(clause => {
      const passages = proof?.rules[prefix + clause]?.passages ?? [];
      const faq = row.faqs.find(item => item.clause === clause);
      return <article key={clause} className="grid gap-3 border-t border-line pt-4">
        <h3 className="font-semibold text-[var(--accent)]">Điều {clause.slice(1)} · {clause}</h3>
        {faq ? <div><b>{faq.question}</b><p className="mt-1 whitespace-pre-wrap">{faq.answer}</p></div> :
          <p>Chưa có FAQ liên kết.</p>}
        {!passages.length && <p>Chưa có trích dẫn nguồn.</p>}
        {passages.map((passage, index) => {
          const file = proof?.files[passage.file_id];
          return <details key={index} className="rounded-xl bg-page p-3 text-caption">
            <summary className="cursor-pointer font-semibold">{file?.publisher ?? passage.file_id} · Dòng {passage.line_start}–{passage.line_end}</summary>
            <p className="my-2">{passage.heading_path.join(" / ")}</p>
            <blockquote className="border-l-2 border-field pl-3">{passage.original_meaning}</blockquote>
            {file && <p className="mt-3 text-muted">{file.path} · {file.license}<br />{file.url}</p>}
          </details>;
        })}
      </article>;
    })}
    {!!Object.keys(row.evidence).length && <details className="min-w-0">
      <summary className="cursor-pointer py-2 text-label">Toàn bộ hồ sơ nguồn và đối chiếu</summary>
      <pre className="max-h-72 overflow-auto rounded-lg bg-page p-3 text-caption whitespace-pre-wrap [overflow-wrap:anywhere]">{JSON.stringify(row.evidence, null, 2)}</pre>
    </details>}
  </div>;
}
