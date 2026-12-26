import type { Readiness } from "../lib/api";

const symbols = {
  checking: "M-10 0h1 M0 0h1 M10 0h1",
  ready: "M-11 0l7 7 15-15",
  unavailable: "M0-11V2 M0 10v.5",
  unreachable: "M-8-8L8 8 M8-8L-8 8",
};

export function StatusGraphic({ status }: { status: Readiness | "checking" }) {
  return (
    <svg className="w-36 max-w-[40vw]" aria-hidden="true" viewBox="0 0 224 184" fill="none">
      <defs>
        <linearGradient id="edge">
          <stop stopColor="var(--line)" />
          <stop offset=".48" stopColor="var(--raised)" />
          <stop offset=".54" stopColor="var(--line)" />
          <stop offset="1" stopColor="var(--field)" />
        </linearGradient>
        <linearGradient id="surface" x2=".7" y2="1">
          <stop stopColor="var(--surface)" />
          <stop offset="1" stopColor="var(--raised)" />
        </linearGradient>
        <g id="layer">
          <path fill="url(#edge)" d="M42 62v16q0 5 9 9l48 23q13 6 26 0l48-23q9-4 9-9V62Z" />
          <path fill="url(#surface)" stroke="var(--surface)" strokeWidth="2"
            d="M51 54l48-23q13-6 26 0l48 23q18 8 0 16l-48 23q-13 6-26 0L51 70q-18-8 0-16Z" />
          <path d="M57 81l20 9" stroke="var(--muted)" strokeWidth="4" strokeLinecap="round" />
          <circle cx="166" cy="81" r="2.5" fill="currentColor" />
          <circle cx="157" cy="85" r="2.5" fill="currentColor" />
        </g>
      </defs>
      <path d="M28 117l84-41 84 41-84 44Z" stroke="var(--field)" strokeDasharray="3 4" />
      <use href="#layer" y="54" />
      <use href="#layer" y="27" />
      <use href="#layer" />
      <g transform="translate(112 52)">
        <circle r="34" fill="currentColor" opacity=".13" />
        <circle r="27" fill="currentColor" stroke="var(--surface)" strokeWidth="4" />
        <path d={symbols[status]} stroke="var(--surface)" strokeWidth="4.5"
          strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </svg>
  );
}
