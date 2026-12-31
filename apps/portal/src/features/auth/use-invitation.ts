import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { notifySessionChange } from "./session";
import { requestCode, startLocalHR, verifyCode } from "./api";

export function useInvitation() {
  const [token, setToken] = useState<string>();
  const [localHR, setLocalHR] = useState(false);
  const [challenge, setChallenge] = useState("");
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);
  const busy = useRef(false);
  const router = useRouter();
  const form = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function openLink() {
      const params = new URLSearchParams(location.hash.slice(1));
      const secret = params.get("hr") || params.get("token");
      if (secret) setLocalHR(!!params.get("hr"));
      if (location.hash) history.replaceState(history.state, "", location.pathname);
      if (secret) {
        setChallenge("");
        setFailed(false);
        setToken(secret);
      } else {
        setToken(current => current ?? "");
      }
    }
    openLink();
    window.addEventListener("hashchange", openLink);
    return () => window.removeEventListener("hashchange", openLink);
  }, []);

  useEffect(() => {
    if (challenge) form.current?.querySelector("input")?.focus();
  }, [challenge]);

  async function send() {
    if (!token || busy.current) return;
    busy.current = true;
    setPending(true);
    setFailed(false);
    setChallenge("");
    try {
      if (localHR) {
        await startLocalHR(token);
        notifySessionChange();
        window.location.replace("/hr");
        return;
      }
      setChallenge(await requestCode(token));
    } catch {
      setFailed(true);
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  async function verify(otp: string): Promise<"verified" | "invalid"> {
    busy.current = true;
    setPending(true);
    try {
      if (await verifyCode(challenge, otp) === "invalid") return "invalid";
      notifySessionChange();
      router.replace("/dashboard");
      return "verified";
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  return { form, token, challenge, pending, failed, localHR, send, verify };
}
