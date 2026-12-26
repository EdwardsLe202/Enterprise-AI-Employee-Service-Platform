import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { WorkspaceHeader } from "@/components/layouts/header";
import { PublicLayout } from "@/components/layouts/public-layout";
import { Card } from "@/components/ui/card";

export default async function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  const session = (await cookies()).get("portal_session");
  if (!session) redirect("/invitation");
  const response = await fetch(new URL("/api/v1/me", process.env.API_INTERNAL_URL), {
    headers: { cookie: `portal_session=${encodeURIComponent(session.value)}` },
    cache: "no-store",
    redirect: "error",
    signal: AbortSignal.timeout(6000),
  }).catch(() => null);
  if (response?.status === 401 || response?.status === 403) redirect("/invitation");
  if (!response?.ok) {
    return (
      <PublicLayout>
        <Card className="grid gap-4 p-8 text-center">
          <h1>Chưa thể kiểm tra phiên đăng nhập</h1>
          <a href="/dashboard" className="text-info underline">Thử lại</a>
        </Card>
      </PublicLayout>
    );
  }
  return (
    <>
      <WorkspaceHeader />
      <main className="mx-auto max-w-[76rem] px-gutter py-6 sm:py-11">
        {children}
      </main>
    </>
  );
}
