import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <main className="container flex min-h-screen flex-col items-center justify-center gap-8 text-center">
      <div className="space-y-4">
        <h1 className="text-4xl font-bold tracking-tight sm:text-6xl">
          CarCompass <span className="text-primary">AI</span>
        </h1>
        <p className="mx-auto max-w-xl text-lg text-muted-foreground">
          From &ldquo;I don&rsquo;t know what car to buy&rdquo; to &ldquo;I&rsquo;m
          confident in my decision.&rdquo; An AI advisor that understands your needs and
          returns an explainable shortlist.
        </p>
      </div>
      <div className="flex gap-4">
        <Link href="/register" className={buttonVariants()}>
          Get started
        </Link>
        <Link href="/login" className={buttonVariants({ variant: "outline" })}>
          Sign in
        </Link>
        <Link href="/cars" className={buttonVariants({ variant: "ghost" })}>
          Browse cars
        </Link>
      </div>
    </main>
  );
}
