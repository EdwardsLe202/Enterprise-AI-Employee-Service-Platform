import { createContext, useContext } from "react";
import type { Profile } from "./types";

export const Session = createContext<Profile | null>(null);

export function useWorkspace() {
  const profile = useContext(Session);
  if (!profile) throw new Error("Missing workspace session");
  return profile;
}
