"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

export function MappingForm({
  githubUsers,
  employees
}: {
  githubUsers: Array<{ id: string; githubUsername: string }>;
  employees: Array<{ id: string; fullName: string }>;
}) {
  const router = useRouter();
  const [status, setStatus] = useState<string | null>(null);
  const canSubmit = githubUsers.length > 0 && employees.length > 0;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const githubUserId = String(formData.get("githubUserId") ?? "").trim();
    const employeeId = String(formData.get("employeeId") ?? "").trim();

    if (!githubUserId) {
      setStatus("Pick a synced GitHub user first.");
      return;
    }

    const response = await fetch("/api/github-users/mapping", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        githubUserId,
        employeeId
      })
    });

    const result = await response.json();

    if (!response.ok) {
      setStatus(result.error ?? "Mapping failed.");
      return;
    }

    setStatus("Mapping saved.");
    router.refresh();
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="grid gap-3 rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5"
    >
      <div className="grid gap-3 lg:grid-cols-2">
        <label className="grid gap-2 text-sm text-slate-700">
          <span>GitHub user</span>
          <select
            name="githubUserId"
            defaultValue=""
            disabled={!canSubmit}
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none disabled:cursor-not-allowed disabled:opacity-60"
          >
            <option value="">Select GitHub user</option>
            {githubUsers.map((user) => (
              <option key={user.id} value={user.id}>
                {user.githubUsername}
              </option>
            ))}
          </select>
        </label>

        <label className="grid gap-2 text-sm text-slate-700">
          <span>Employee</span>
          <select
            name="employeeId"
            defaultValue=""
            disabled={!canSubmit}
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none disabled:cursor-not-allowed disabled:opacity-60"
          >
            <option value="">Unmap employee</option>
            {employees.map((employee) => (
              <option key={employee.id} value={employee.id}>
                {employee.fullName}
              </option>
            ))}
          </select>
        </label>
      </div>

      {!canSubmit ? <p className="text-sm text-slate-600">Run sync first so GitHub users exist locally, then map them here.</p> : null}
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <button
          type="submit"
          disabled={!canSubmit}
          className="rounded-full bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          Save Mapping
        </button>
        {status ? <p className="text-sm text-slate-600">{status}</p> : null}
      </div>
    </form>
  );
}
