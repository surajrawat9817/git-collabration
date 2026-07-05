import Link from "next/link";
import { MappingForm } from "@/components/mapping-form";
import { EmployeeForm } from "@/components/employee-form";
import { PageShell } from "@/components/page-shell";
import { listEmployees } from "@/services/employee-service";
import { prisma } from "@/lib/prisma";

export const dynamic = "force-dynamic";
export const revalidate = 0;

export default async function EmployeesPage({
  searchParams
}: {
  searchParams?: Promise<{ q?: string }>;
}) {
  const params = await searchParams;
  const query = params?.q ?? "";
  const employees = (await listEmployees(query)) as Awaited<ReturnType<typeof listEmployees>>;
  const githubUsers = await prisma.githubUser.findMany({
    include: {
      employee: true
    },
    orderBy: {
      githubUsername: "asc"
    }
  });
  const allEmployees = await prisma.employee.findMany({
    orderBy: {
      fullName: "asc"
    }
  });

  return (
    <PageShell title="Employees" description="Create employees, review records, and manage GitHub account mappings from one place.">
      <div className="grid gap-6">
        <section className="grid gap-6 xl:grid-cols-2">
          <div className="grid content-start gap-0 self-start">
            <div className="flex h-[400px] flex-col rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Add New Employee</p>
                  <h2 className="mt-1 text-lg font-semibold tracking-[-0.02em] text-slate-950">Create employee</h2>
                </div>
              </div>
              <div className="mt-3 flex-1 overflow-auto pr-1">
                <EmployeeForm />
              </div>
            </div>

            <section id="mapping" className="scroll-mt flex h-[400px] flex-col rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5">
              <div>
                <p className="text-xs uppercase tracking-[0.32em] text-slate-500">GitHub Mapping</p>
                <h2 className="mt-1 text-lg font-semibold tracking-[-0.02em] text-slate-950">Map synced accounts to employees</h2>
              </div>

              <div className="mt-3 flex-1 overflow-auto pr-1">
                <MappingForm
                  githubUsers={githubUsers.map((user) => ({
                    id: user.id,
                    githubUsername: user.githubUsername
                  }))}
                  employees={allEmployees.map((employee) => ({
                    id: employee.id,
                    fullName: employee.fullName
                  }))}
                />
              </div>
            </section>
          </div>

          <div className="grid gap-4">
            <form className="rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5">
              <div className="grid gap-3 md:grid-cols-[1fr_auto] md:items-end">
                <label className="grid gap-2 text-sm text-slate-700">
                  <span>Search employees</span>
                  <input
                    name="q"
                    defaultValue={query}
                    placeholder="Search employees"
                    className="w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400"
                  />
                </label>
                <button className="h-12 rounded-full bg-slate-950 px-5 text-sm font-semibold text-white transition hover:bg-slate-800">
                  Search
                </button>
              </div>
            </form>


            <div className="rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Employee directory</p>
                  <h2 className="mt-1 text-lg font-semibold tracking-[-0.02em] text-slate-950">All employees</h2>
                </div>
                <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-600">
                  {employees.length} total
                </span>
              </div>

              <div className="mt-3 grid gap-4">
                {employees.length === 0 ? (
                  <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6 text-sm text-slate-500">No employees found.</div>
                ) : (
                  <div className="grid gap-3">
                    {employees.map((employee) => (
                      <Link
                        key={employee.id}
                        href={`/employees/${employee.id}`}
                        className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 transition hover:-translate-y-0.5 hover:border-slate-400 hover:bg-white"
                      >
                        <div className="flex items-center justify-between gap-4">
                          <div className="min-w-0">
                            <h3 className="truncate text-base font-semibold tracking-[-0.02em] text-slate-950">{employee.fullName}</h3>
                            <p className="mt-0.5 truncate text-sm text-slate-500">{employee.email ?? "No email"}</p>
                            {employee.department ? <p className="mt-1 text-xs uppercase tracking-[0.22em] text-slate-400">{employee.department}</p> : null}
                          </div>
                          <span className="shrink-0 rounded-full border border-slate-200 bg-white px-3 py-1 text-xs text-slate-600">
                            {employee.githubUsers.length} mapped
                          </span>
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>
      </div>
    </PageShell>
  );
}
