import { WorkspaceHeader } from "@/components/layouts/header";

export default function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <WorkspaceHeader />
      <main className="mx-auto max-w-[76rem] px-gutter py-6 sm:py-11">
        {children}
      </main>
    </>
  );
}
