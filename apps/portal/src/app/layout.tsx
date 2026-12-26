import type { Metadata } from "next";
import "@fontsource/be-vietnam-pro/latin-400.css";
import "@fontsource/be-vietnam-pro/vietnamese-400.css";
import "@fontsource/be-vietnam-pro/latin-600.css";
import "@fontsource/be-vietnam-pro/vietnamese-600.css";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "Trạng thái hệ thống · Cổng nhân viên",
    template: "%s · Cổng nhân viên",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body className="bg-page text-body text-ink">{children}</body>
    </html>
  );
}
