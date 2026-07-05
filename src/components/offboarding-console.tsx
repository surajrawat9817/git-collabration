"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { formatDateTimeIST } from "@/lib/date";

type EmployeeSummary = {
  id: string;
  fullName: string;
  email: string | null;
};

type RemovalRequestView = {
  id: string;
  status: string;
  reason: string | null;
  requestedBy: string | null;
  executedAt: Date | null;
  githubUser: {
    id: string;
    githubUsername: string;
  } | null;
  repository: {
    id: string;
    name: string;
    fullName: string;
  } | null;
  createdAt: Date;
};

export function OffboardingConsole({
  employees,
  removalRequests
}: {
  employees: EmployeeSummary[];
  removalRequests: RemovalRequestView[];
}) {
  const router = useRouter();
  const [status, setStatus] = useState<string | null>(null);
  const [employeeId, setEmployeeId] = useState("");
  const [reason, setReason] = useState("");

  async function removeEmployee(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus(null);

    const response = await fetch("/api/offboarding/remove", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        employeeId,
        reason: reason.trim() || null,
        requestedBy: "admin"
      })
    });

    const result = await response.json();
    if (!response.ok) {
      setStatus(result.error ?? "Unable to remove employee access.");
      return;
    }

    const removedCount = result.result?.removed ?? 0;
    setReason("");
    setEmployeeId("");
    setStatus(removedCount > 0 ? `Removed access from ${removedCount} repository target(s).` : "Employee had no active access to remove.");
    router.refresh();
  }

  async function executeRemovalRequest(removalRequestId: string) {
    setStatus(null);

    const response = await fetch(`/api/removal-requests/${removalRequestId}/execute`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        executedBy: "admin"
      })
    });

    const result = await response.json();
    if (!response.ok) {
      setStatus(result.error ?? "Unable to execute removal request.");
      return;
    }

    setStatus("Removal request executed.");
    router.refresh();
  }

  return (
    <div className="grid gap-6">
      <form onSubmit={removeEmployee} className="grid gap-4 rounded-[2rem] border border-slate-200 bg-white p-5 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-6">
        <div>
          <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Offboarding</p>
          <h2 className="mt-2 text-xl font-semibold tracking-[-0.02em] text-slate-950">Remove employee access</h2>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <label className="grid gap-2 text-sm text-slate-700">
            <span>Employee to remove</span>
            <select
              value={employeeId}
              onChange={(event) => setEmployeeId(event.target.value)}
              className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none"
            >
              <option value="">Select employee</option>
              {employees.map((employee) => (
                <option key={employee.id} value={employee.id}>
                  {employee.fullName} {employee.email ? `(${employee.email})` : ""}
                </option>
              ))}
            </select>
          </label>
          <label className="grid gap-2 text-sm text-slate-700">
            <span>Reason</span>
            <input
              value={reason}
              onChange={(event) => setReason(event.target.value)}
              placeholder="Optional offboarding reason"
              className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400"
            />
          </label>
        </div>
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <button type="submit" disabled={!employeeId} className="rounded-full bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50">
            Remove Employee
          </button>
          {status ? <p className="text-sm text-slate-600">{status}</p> : null}
        </div>
      </form>

      <section className="grid gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.32em] text-slate-500">Removal Requests</p>
          <h2 className="mt-2 text-xl font-semibold tracking-[-0.02em] text-slate-950">Recent removal requests</h2>
        </div>
        <div className="grid gap-3">
          {removalRequests.length === 0 ? (
            <div className="rounded-[2rem] border border-slate-200 bg-white p-6 text-sm text-slate-500">No removal requests yet.</div>
          ) : (
            removalRequests.map((request) => (
              <article key={request.id} className="rounded-[2rem] border border-slate-200 bg-white p-5 shadow-[0_18px_60px_rgba(15,23,42,0.06)]">
                <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
                  <div>
                    <p className="text-sm font-semibold tracking-[-0.01em] text-slate-950">
                      @{request.githubUser?.githubUsername ?? "unknown"} · {request.repository?.name ?? "unknown"}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">Reason: {request.reason ?? "n/a"}</p>
                    <p className="mt-1 text-xs text-slate-500">Requested by {request.requestedBy ?? "unknown"} on {formatDateTimeIST(request.createdAt)}</p>
                  </div>
                  <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-700">{request.status}</span>
                </div>
                <div className="mt-4 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => executeRemovalRequest(request.id)}
                    disabled={request.status !== "PENDING"}
                    className="rounded-full bg-slate-950 px-4 py-2 text-xs font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Execute Removal
                  </button>
                </div>
              </article>
            ))
          )}
        </div>
      </section>
    </div>
  );
}
