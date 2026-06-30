import { SiteHeader } from "@/components/site-header";

export default function CarsLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col">
      <SiteHeader />
      <div className="container flex-1 py-8">{children}</div>
    </div>
  );
}
