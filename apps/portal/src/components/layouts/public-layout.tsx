import { Brand } from "@/components/layouts/brand";
import { ThemeToggle } from "@/app/theme-toggle";
import styles from "@/app/status.module.css";

export function PublicLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className={styles.scene}>
      <header className="flex items-center justify-between gap-2 px-gutter py-4 sm:py-6">
        <Brand />
        <ThemeToggle />
      </header>
      <main className="grid grow grid-cols-1 place-items-center px-gutter pt-4 pb-16 sm:pb-24">
        {children}
      </main>
    </div>
  );
}
