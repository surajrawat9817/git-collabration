import Link from "next/link";
import { PageShell } from "@/components/page-shell";
import { listRepositories, type RepositoryVisibilityFilter } from "@/services/repository-service";

export const dynamic = "force-dynamic";
export const revalidate = 0;

export default async function RepositoriesPage({
  searchParams
}: {
  searchParams?: Promise<{ q?: string; visibility?: RepositoryVisibilityFilter }>;
}) {
  const params = await searchParams;
  const query = params?.q ?? "";
  const visibility = params?.visibility ?? "all";
  const repositories = (await listRepositories(query, visibility)) as Awaited<ReturnType<typeof listRepositories>>;

  return (
    <PageShell title="Repositories">
      <div className="grid gap-6">
        <section className="rounded-[2rem] border border-slate-200 bg-white p-5 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-6">
          <form className="grid gap-4 lg:grid-cols-[1fr_220px_auto] lg:items-end">
            <label className="grid gap-2 text-sm text-slate-700">
              <span>Search repositories</span>
              <input
                name="q"
                defaultValue={query}
                placeholder="Search repositories"
                className="w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400"
              />
            </label>
            <label className="grid gap-2 text-sm text-slate-700">
              <span>Visibility</span>
              <select
                name="visibility"
                defaultValue={visibility}
                className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none"
              >
                <option value="all">All repositories</option>
                <option value="public">Public only</option>
                <option value="private">Private only</option>
              </select>
            </label>
            <button className="rounded-full bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800">
              Search
            </button>
          </form>
        </section>

        <div className="grid gap-4">
          {repositories.length === 0 ? (
            <div className="rounded-[2rem] border border-slate-200 bg-white p-6 text-sm text-slate-500">No repositories found.</div>
          ) : (
            repositories.map((repository) => (
              <article key={repository.id} className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur">
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <Link href={`/repositories/${repository.id}`} className="text-xl font-semibold tracking-[-0.02em] text-slate-950 hover:underline">
                      {repository.name}
                    </Link>
                    <p className="mt-1 truncate text-sm text-slate-500">{repository.fullName}</p>
                  </div>
                  <div className="flex gap-2 text-xs">
                    <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-slate-700">
                      {repository.isActive ? "active" : "inactive"}
                    </span>
                    {repository.archived ? <span className="rounded-full border border-slate-200 bg-white px-3 py-1 text-slate-500">archived</span> : null}
                  </div>
                </div>
              </article>
            ))
          )}
        </div>
      </div>
    </PageShell>
  );
}
