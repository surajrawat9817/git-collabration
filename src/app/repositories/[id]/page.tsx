import Link from "next/link";
import { notFound } from "next/navigation";
import { PageShell } from "@/components/page-shell";
import { getRepositoryByIdentifier } from "@/services/repository-service";

export const dynamic = "force-dynamic";
export const revalidate = 0;

export default async function RepositoryDetailPage({
  params
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const repository = await getRepositoryByIdentifier(id);

  if (!repository) {
    notFound();
  }

  const collaboratorNames = repository.repositoryAccess.map((access) => access.githubUser.githubUsername);

  return (
    <PageShell title={repository.name} description="Repository details and synced collaborators.">
      <div className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur">
          <p className="text-xs uppercase tracking-[0.28em] text-sky-600">Repository</p>
          <div className="mt-4 space-y-3 text-sm text-slate-600">
            <p>Name: {repository.name}</p>
            <p>Full name: {repository.fullName}</p>
            <p>Status: {repository.isActive ? "active" : "inactive"}</p>
            {repository.liveUrl ? (
              <p>
                URL:{" "}
                <a href={repository.liveUrl} target="_blank" rel="noreferrer" className="text-sky-700 underline">
                  {repository.liveUrl}
                </a>
              </p>
            ) : null}
          </div>
          <div className="mt-4">
            <Link href="/repositories" className="inline-flex rounded-full bg-sky-500 px-5 py-3 text-sm font-semibold text-white">
              Back to repositories
            </Link>
          </div>
        </section>

        <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur">
          <p className="text-xs uppercase tracking-[0.28em] text-sky-600">Collaborators</p>
          <div className="mt-4 space-y-3">
            {collaboratorNames.length === 0 ? (
              <p className="text-sm text-slate-500">No collaborators recorded for this repository.</p>
            ) : (
              collaboratorNames.map((name) => (
                <div key={name} className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
                  @{name}
                </div>
              ))
            )}
          </div>
        </section>
      </div>
    </PageShell>
  );
}
