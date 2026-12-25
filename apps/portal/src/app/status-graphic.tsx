import type { Readiness } from "../lib/api";

const symbols = {
  checking: "M-10 0h1 M0 0h1 M10 0h1",
  ready: "M-11 0l7 7 15-15",
  unavailable: "M0-11V2 M0 10v.5",
  unreachable: "M-8-8L8 8 M8-8L-8 8",
};

export function StatusGraphic({ status }: { status: Readiness | "checking" }) {
  return (
    <svg className="graphic" aria-hidden="true" viewBox="0 0 224 184" fill="none">
      <defs>
        <linearGradient id="edge">
          <stop stopColor="#97c7c2" />
          <stop offset=".48" stopColor="#c5e4de" />
          <stop offset=".54" stopColor="#82b3b2" />
          <stop offset="1" stopColor="#598d92" />
        </linearGradient>
        <linearGradient id="surface" x2=".7" y2="1">
          <stop stopColor="white" />
          <stop offset="1" stopColor="#d9f1eb" />
        </linearGradient>
        <g id="layer">
          <path fill="url(#edge)" d="M42 62v16q0 5 9 9l48 23q13 6 26 0l48-23q9-4 9-9V62Z" />
          <path fill="url(#surface)" stroke="#fff" strokeWidth="2"
            d="M51 54l48-23q13-6 26 0l48 23q18 8 0 16l-48 23q-13 6-26 0L51 70q-18-8 0-16Z" />
          <path d="M57 81l20 9" stroke="#488686" strokeWidth="4" strokeLinecap="round" />
          <circle cx="166" cy="81" r="2.5" fill="#cbfff2" />
          <circle cx="157" cy="85" r="2.5" fill="#cbfff2" />
        </g>
      </defs>
      <path d="M28 117l84-41 84 41-84 44Z" stroke="#98bfbc" strokeDasharray="3 4" />
      <use href="#layer" y="54" />
      <use href="#layer" y="27" />
      <use href="#layer" />
      <g transform="translate(112 52)">
        <circle r="34" fill="currentColor" opacity=".13" />
        <circle r="27" fill="currentColor" stroke="white" strokeWidth="4" />
        <path d={symbols[status]} stroke="white" strokeWidth="4.5"
          strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </svg>
  );
}
