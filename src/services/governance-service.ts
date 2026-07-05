import { prisma } from "@/lib/prisma";
import { recordAuditEvent } from "@/services/audit-service";

export async function listAuditLogs(limit = 50) {
  return prisma.auditLog.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: limit
  });
}

export async function listApprovalRequests(limit = 50) {
  return prisma.approvalRequest.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: limit
  });
}

export async function createApprovalRequest(input: {
  requestType: string;
  referenceId?: string | null;
  requestedBy?: string | null;
}) {
  const request = await prisma.approvalRequest.create({
    data: {
      requestType: input.requestType.trim(),
      referenceId: input.referenceId?.trim() || null,
      status: "PENDING",
      requestedBy: input.requestedBy ?? "admin"
    }
  });

  await recordAuditEvent({
    actionType: "APPROVAL_REQUEST_CREATED",
    entityType: "approval_requests",
    entityId: request.id,
    performedBy: input.requestedBy ?? "admin",
    details: {
      requestType: request.requestType,
      referenceId: request.referenceId
    }
  });

  return request;
}

export async function updateApprovalRequestStatus(
  id: string,
  input: {
    status: "APPROVED" | "REJECTED";
    actedBy?: string | null;
  }
) {
  const request = await prisma.approvalRequest.update({
    where: { id },
    data: {
      status: input.status,
      approvedBy: input.actedBy ?? "admin",
      approvedAt: new Date()
    }
  });

  if (request.requestType === "BULK_OFFBOARDING" && request.referenceId) {
    const bulkBatch = await prisma.bulkOffboardingBatch.findUnique({
      where: { approvalRequestId: request.id }
    });

    if (bulkBatch) {
      if (input.status === "APPROVED") {
        await prisma.bulkOffboardingBatch.update({
          where: { id: bulkBatch.id },
          data: {
            status: "APPROVED",
            approvedAt: new Date(),
            rejectionReason: null
          }
        });

        const { executeBulkOffboardingBatch } = await import("@/services/offboarding-service");
        await executeBulkOffboardingBatch(bulkBatch.id, input.actedBy ?? "admin");
      } else {
        await prisma.bulkOffboardingBatch.update({
          where: { id: bulkBatch.id },
          data: {
            status: "REJECTED",
            rejectionReason: "Rejected via governance workflow"
          }
        });
      }
    }
  }

  await recordAuditEvent({
    actionType: input.status === "APPROVED" ? "APPROVAL_REQUEST_APPROVED" : "APPROVAL_REQUEST_REJECTED",
    entityType: "approval_requests",
    entityId: request.id,
    performedBy: input.actedBy ?? "admin",
    details: {
      requestType: request.requestType,
      referenceId: request.referenceId
    }
  });

  return request;
}
