import { PageShell } from "@/components/page-shell";
import { StatCard } from "@/components/stat-card";
import { SyncButton } from "@/components/sync-button";
import { getDashboardOverview, type DashboardOverview } from "@/services/dashboard-service";

export const dynamic = "force-dynamic";
export const revalidate = 0;

export default async function DashboardPage() {
  const overview: DashboardOverview = await getDashboardOverview();

  return (
    <PageShell title="Dashboard">
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard href="/repositories" label="Repositories" value={overview.repositories} subtext="Stored locally from GitHub" />
        <StatCard href="/collaborators" label="Collaborators" value={overview.collaborators} subtext="Unique GitHub identities" />
        <StatCard href="/employees#mapping" label="Mapped Users" value={overview.mappedUsers} subtext="Employee mappings" />
        <StatCard href="/sync-status" label="Sync Jobs" value={overview.syncJobs} subtext="Sync history and status" />
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <div className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur">
          <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Manual Sync</p>
          <h2 className="mt-3 text-2xl font-semibold tracking-[-0.03em] text-slate-950">Refresh GitHub data on demand</h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            GitHub remains the source of truth. Sync is user-driven and keeps the local database aligned with repository access.
          </p>
          <div className="mt-5">
            <SyncButton />
          </div>
        </div>

        <div className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur">
          <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Recent Sync Jobs</p>
          <div className="mt-4 space-y-3">
            {overview.recentJobs.length === 0 ? (
              <p className="text-sm text-slate-500">No sync jobs recorded yet.</p>
            ) : (
              overview.recentJobs.map((job) => (
                <div key={job.id} className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3">
                  <p className="text-sm font-medium text-slate-900">{job.status}</p>
                  <p className="mt-1 text-xs text-slate-500">
                    {job.repositoriesScanned} repositories, {job.collaboratorsFound} collaborators, {job.errorCount} errors
                  </p>
                </div>
              ))
            )}
          </div>
        </div>
      </section>
    </PageShell>
  );
}
