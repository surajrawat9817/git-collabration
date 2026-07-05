import { ReactNode } from "react";
import { LogoutButton } from "@/components/logout-button";
import { SiteNav } from "@/components/site-nav";

export async function PageShell({
  title,
  description,
  children
}: {
  title: string;
  description?: string;
  children: ReactNode;
}) {
  return (
    <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-4 py-4 sm:px-6 sm:py-6 lg:px-8">
      <header className="mb-8 rounded-[2rem] border border-slate-200 bg-white/95 px-5 py-5 shadow-[0_18px_60px_rgba(15,23,42,0.08)] backdrop-blur sm:px-6 lg:px-8">
        <div className="flex flex-col gap-5 lg:gap-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
            <div className="max-w-2xl">
              <p className="text-xs uppercase tracking-[0.36em] text-slate-500">GitHub Collaborator Access Manager</p>
              <h1 className="mt-2 text-3xl font-semibold tracking-[-0.03em] text-slate-950 sm:text-[2.125rem]">{title}</h1>
              {description ? <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">{description}</p> : null}
            </div>
            <div className="flex items-center justify-end gap-3">
              <LogoutButton />
            </div>
          </div>

          <div className="border-t border-slate-100 pt-4">
            <SiteNav />
          </div>
        </div>
      </header>
      <main className="flex-1">{children}</main>
    </div>
  );
}
