import { PublicLayout } from "@/components/layouts/public-layout";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return <PublicLayout>{children}</PublicLayout>;
}
