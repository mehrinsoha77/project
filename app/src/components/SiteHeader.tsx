"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";
import { cn } from "@/lib/utils";

// /today is static HTML (public/today), not a Next route: link to it with a plain <a>, since a
// <Link> prefetches /today?_rsc=… and gets a 404 on every page.
const NAV = [
  { href: "/dashboard", label: "Dashboard", short: "Dashboard" },
  { href: "/today", label: "Today", short: "Today" },
  { href: "/discover/1", label: "Booth screens", short: "Booth" },
  { href: "/demo", label: "Replay demo", short: "Replay" },
];

export function SiteHeader() {
  const path = usePathname();
  const [dark, setDark] = useState(false);
  useEffect(() => setDark(document.documentElement.classList.contains("dark")), []);
  const toggle = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    try {
      localStorage.setItem("nadinet.theme", next ? "dark" : "light");
    } catch {
      /* theme just won't persist */
    }
  };
  return (
    <header className="sticky top-0 z-[1100] border-b bg-background/85 backdrop-blur">
      <div className="container flex h-14 items-center gap-2 sm:gap-4">
        <Link href="/" className="flex shrink-0 items-center gap-2 font-semibold">
          <img src="/logo.svg" alt="NadiNet" className="h-7 w-7" />
          <span className="hidden min-[420px]:inline">NadiNet</span>
          <span className="bn hidden text-sm font-normal text-muted-foreground sm:inline">নদীনেট</span>
        </Link>
        <nav className="ml-auto flex min-w-0 items-center gap-0 text-xs min-[360px]:gap-0.5 min-[360px]:text-sm sm:gap-1">
          {NAV.map((n) => {
            const cls = cn(
              "whitespace-nowrap rounded-md px-1.5 py-1.5 text-muted-foreground transition-colors hover:text-foreground sm:px-2.5",
              path?.startsWith(n.href) && "bg-muted text-foreground",
            );
            const body = (
              <>
                <span className="sm:hidden">{n.short}</span>
                <span className="hidden sm:inline">{n.label}</span>
              </>
            );
            return n.href === "/today" ? (
              <a key={n.href} href={n.href} className={cls}>
                {body}
              </a>
            ) : (
              <Link key={n.href} href={n.href} className={cls}>
                {body}
              </Link>
            );
          })}
          <button
            onClick={toggle}
            aria-label={dark ? "Switch to light theme" : "Switch to dark theme"}
            className="ml-1 rounded-md p-2 text-muted-foreground hover:bg-muted hover:text-foreground"
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
        </nav>
      </div>
    </header>
  );
}
