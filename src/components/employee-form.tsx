"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

const departments = [
  "Engineering",
  "Product",
  "Design",
  "Operations",
  "Finance",
  "Human Resources",
  "Marketing",
  "Sales",
  "Support",
  "Other"
];

export function EmployeeForm() {
  const router = useRouter();
  const [status, setStatus] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const formData = new FormData(form);
    const payload = {
      fullName: String(formData.get("fullName") ?? "").trim(),
      email: String(formData.get("email") ?? "").trim(),
      department: String(formData.get("department") ?? "").trim(),
      notes: String(formData.get("notes") ?? "").trim()
    };

    setStatus(null);

    const response = await fetch("/api/employees", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(payload)
    });

    const result = await response.json();

    if (!response.ok) {
      setStatus(result.error ?? "Unable to create employee.");
      return;
    }

    form.reset();
    setStatus("Employee created. Showing the full employee list.");
    router.replace("/employees");
    router.refresh();
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="grid gap-3 rounded-[2rem] border border-slate-200 bg-white p-4 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:p-5"
    >
      <div className="grid gap-3 md:grid-cols-2">
        <label className="grid gap-2 text-sm text-slate-700">
          <span>Full name</span>
          <input
            name="fullName"
            placeholder="Full name"
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none text-slate-900 placeholder:text-slate-400"
          />
        </label>
        <label className="grid gap-2 text-sm text-slate-700">
          <span>Email</span>
          <input
            name="email"
            type="email"
            placeholder="Email"
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none text-slate-900 placeholder:text-slate-400"
          />
        </label>
      </div>

      <div className="grid gap-3 md:grid-cols-[1fr_1fr]">
        <label className="grid gap-2 text-sm text-slate-700">
          <span>Department</span>
          <select
            name="department"
            defaultValue=""
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none text-slate-900"
          >
            <option value="">Select department</option>
            {departments.map((department) => (
              <option key={department} value={department}>
                {department}
              </option>
            ))}
          </select>
        </label>
        <label className="grid gap-2 text-sm text-slate-700">
          <span>Notes</span>
          <input
            name="notes"
            placeholder="Notes"
            className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none text-slate-900 placeholder:text-slate-400"
          />
        </label>
      </div>

      <div className="flex flex-col gap-2 pt-0 sm:flex-row sm:items-center sm:justify-between">
        <button type="submit" className="rounded-full bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800">
          Create Employee
        </button>
        {status ? <p className="text-sm text-slate-600">{status}</p> : null}
      </div>
    </form>
  );
}
