import { Prisma } from "@prisma/client";
import { prisma } from "@/lib/prisma";

type AuditDetails = Prisma.InputJsonValue;

export async function recordAuditEvent(input: {
  actionType: string;
  entityType: string;
  entityId?: string | null;
  performedBy?: string | null;
  details?: AuditDetails;
}) {
  return prisma.auditLog.create({
    data: {
      actionType: input.actionType,
      entityType: input.entityType,
      entityId: input.entityId ?? null,
      performedBy: input.performedBy ?? null,
      details: input.details ?? {}
    }
  });
}
