import { BulkOffboardingConsole } from "@/components/bulk-offboarding-console";
import { OffboardingConsole } from "@/components/offboarding-console";
import { PageShell } from "@/components/page-shell";
import { listApprovalRequests } from "@/services/governance-service";
import { listEmployees } from "@/services/employee-service";
import { listBulkOffboardingBatches, listRemovalRequests } from "@/services/offboarding-service";

export const dynamic = "force-dynamic";
export const revalidate = 0;

function dedupeEmployeesByEmail<
  T extends {
    id: string;
    fullName: string;
    email: string | null;
    githubUsers: unknown[];
  }
>(employees: T[]) {
  const seenEmails = new Set<string>();
  const uniqueEmployees: T[] = [];

  for (const employee of employees) {
    const normalizedEmail = employee.email?.trim().toLowerCase();

    if (normalizedEmail) {
      if (seenEmails.has(normalizedEmail)) {
        continue;
      }

      seenEmails.add(normalizedEmail);
    }

    uniqueEmployees.push(employee);
  }

  return uniqueEmployees;
}

export default async function OffboardingPage() {
  const [employees, removalRequests, bulkBatches, approvalRequests] = await Promise.all([
    listEmployees(),
    listRemovalRequests(50),
    listBulkOffboardingBatches(25),
    listApprovalRequests(50)
  ]);
  const uniqueEmployees = dedupeEmployeesByEmail(employees).filter((employee) =>
    employee.githubUsers.some((user) => user.repositoryAccess.length > 0)
  );
  const bulkApprovalRequests = approvalRequests.filter((request) => request.requestType === "BULK_OFFBOARDING");

  return (
    <PageShell title="Access Removal" description="Single and bulk collaborator removals with approval-gated execution.">
      <div className="grid gap-6">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-[0_18px_60px_rgba(15,23,42,0.06)]">
          <p className="text-xs uppercase tracking-[0.28em] text-sky-600">Phase 4</p>
          <h2 className="mt-2 text-xl font-semibold text-slate-950">Remove GitHub access safely</h2>
          <p className="mt-2 text-sm text-slate-600">
            Remove a single employee immediately or submit a bulk removal request for approval before execution.
          </p>
        </div>
        <OffboardingConsole
          employees={uniqueEmployees.map((employee) => ({
            id: employee.id,
            fullName: employee.fullName,
            email: employee.email
          }))}
          removalRequests={removalRequests.map((request) => ({
            id: request.id,
            status: request.status,
            reason: request.reason,
            requestedBy: request.requestedBy,
            executedAt: request.executedAt,
            githubUser: request.githubUser
              ? {
                  id: request.githubUser.id,
                  githubUsername: request.githubUser.githubUsername
                }
              : null,
            repository: request.repository
              ? {
                  id: request.repository.id,
                  name: request.repository.name,
                  fullName: request.repository.fullName
                }
              : null,
            createdAt: request.createdAt
          }))}
        />
        <BulkOffboardingConsole
          employees={uniqueEmployees.map((employee) => ({
            id: employee.id,
            fullName: employee.fullName,
            email: employee.email
          }))}
          batches={bulkBatches.map((batch) => ({
            id: batch.id,
            status: batch.status,
            requestedBy: batch.requestedBy,
            reason: batch.reason,
            executedBy: batch.executedBy,
            approvedAt: batch.approvedAt,
            executedAt: batch.executedAt,
            rejectionReason: batch.rejectionReason,
            approvalRequest: batch.approvalRequest
              ? {
                  id: batch.approvalRequest.id,
                  status: batch.approvalRequest.status,
                  requestType: batch.approvalRequest.requestType,
                  referenceId: batch.approvalRequest.referenceId
                }
              : null,
            items: batch.items.map((item) => ({
              id: item.id,
              status: item.status,
              errorMessage: item.errorMessage,
              employee: {
                id: item.employee.id,
                fullName: item.employee.fullName,
                email: item.employee.email
              },
              offboardingJob: item.offboardingJob
                ? {
                    id: item.offboardingJob.id,
                    status: item.offboardingJob.status
                  }
                : null
            })),
            createdAt: batch.createdAt
          }))}
          approvalRequests={bulkApprovalRequests.map((request) => ({
            id: request.id,
            requestType: request.requestType,
            referenceId: request.referenceId,
            status: request.status,
            requestedBy: request.requestedBy,
            approvedBy: request.approvedBy,
            approvedAt: request.approvedAt,
            createdAt: request.createdAt
          }))}
        />
      </div>
    </PageShell>
  );
}
