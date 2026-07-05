import { redirect } from "next/navigation";
import { getSession } from "@/lib/auth";

export default async function LoginPage({
  searchParams
}: {
  searchParams?: Promise<{ from?: string }>;
}) {
  const session = await getSession();
  if (session) {
    redirect("/");
  }

  const params = await searchParams;
  const from = params?.from ?? "/";

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center px-4">
      <form action="/api/auth/login" method="post" className="w-full rounded-3xl border border-slate-200 bg-white p-8 shadow-[0_18px_60px_rgba(15,23,42,0.08)] backdrop-blur">
        <p className="text-xs uppercase tracking-[0.32em] text-sky-600">GitHub Collaborator Access Manager</p>
        <h1 className="mt-3 text-3xl font-semibold text-slate-950">Admin Login</h1>
        <p className="mt-2 text-sm text-slate-600">Sign in to access repository visibility and employee mapping tools.</p>
        <input type="hidden" name="from" value={from} />
        <div className="mt-6 grid gap-4">
          <input
            name="username"
            placeholder="Username"
            autoComplete="username"
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400"
          />
          <input
            name="password"
            type="password"
            placeholder="Password"
            autoComplete="current-password"
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400"
          />
          <button type="submit" className="rounded-2xl bg-sky-500 px-5 py-3 text-sm font-semibold text-white">
            Sign In
          </button>
        </div>
      </form>
    </main>
  );
}
