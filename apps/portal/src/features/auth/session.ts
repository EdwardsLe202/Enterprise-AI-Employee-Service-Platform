// Notify other tabs without sending any identity, token or personal data.
export function sessionChannel() {
  return typeof BroadcastChannel === "undefined" ? null : new BroadcastChannel("portal-session");
}

export function notifySessionChange() {
  const channel = sessionChannel();
  channel?.postMessage("changed");
  channel?.close();
}
