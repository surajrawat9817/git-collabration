import { Prisma } from "@prisma/client";
import { prisma } from "@/lib/prisma";
import { createApprovalRequest } from "@/services/governance-service";
import { githubClient } from "@/services/github/client";
import { recordAuditEvent } from "@/services/audit-service";

function getOwnerAndRepo(fullName: string) {
  const [owner, repo] = fullName.split("/");
  if (!owner || !repo) {
    throw new Error(`Invalid repository full name: ${fullName}`);
  }

  return { owner, repo };
}

function isGithubNotFoundError(error: unknown) {
  return error instanceof Error && /Not Found/i.test(error.message);
}

async function detachGitHubUserIfInactive(tx: Prisma.TransactionClient, githubUserId: string) {
  const remainingAccessCount = await tx.repositoryAccess.count({
    where: {
      githubUserId
    }
  });

  if (remainingAccessCount === 0) {
    await tx.githubUser.update({
      where: { id: githubUserId },
      data: {
        employeeId: null
      }
    });
  }
}

export async function listOffboardingJobs(limit = 25) {
  return prisma.offboardingJob.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: limit,
    include: {
      employee: true,
      items: {
        include: {
          repository: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });
}

export async function listRemovalRequests(limit = 25) {
  return prisma.removalRequest.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: limit,
    include: {
      githubUser: true,
      repository: true
    }
  });
}

export async function listBulkOffboardingBatches(limit = 25) {
  return prisma.bulkOffboardingBatch.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: limit,
    include: {
      approvalRequest: true,
      items: {
        include: {
          employee: true,
          offboardingJob: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });
}

export async function createOffboardingJob(employeeId: string, requestedBy = "admin", reason?: string | null) {
  const employee = await prisma.employee.findUnique({
    where: { id: employeeId },
    include: {
      githubUsers: {
        include: {
          repositoryAccess: {
            include: {
              repository: true
            }
          }
        }
      }
    }
  });

  if (!employee) {
    throw new Error("Employee not found.");
  }

  const repositoriesById = new Map<
    string,
    {
      repositoryId: string;
      repositoryName: string;
      repositoryFullName: string;
    }
  >();

  const removalTargets: Array<{
    githubUserId: string;
    githubUsername: string;
    repositoryId: string;
    repositoryFullName: string;
  }> = [];

  for (const user of employee.githubUsers) {
    for (const access of user.repositoryAccess) {
      repositoriesById.set(access.repositoryId, {
        repositoryId: access.repositoryId,
        repositoryName: access.repository.name,
        repositoryFullName: access.repository.fullName
      });

      removalTargets.push({
        githubUserId: user.id,
        githubUsername: user.githubUsername,
        repositoryId: access.repositoryId,
        repositoryFullName: access.repository.fullName
      });
    }
  }

  const job = await prisma.offboardingJob.create({
    data: {
      employeeId: employee.id,
      status: "PENDING",
      repositoriesTotal: repositoriesById.size,
      repositoriesProcessed: 0,
      repositoriesFailed: 0,
      startedAt: new Date()
    }
  });

  await prisma.offboardingJobItem.createMany({
    data: Array.from(repositoriesById.values()).map((repository) => ({
      offboardingJobId: job.id,
      repositoryId: repository.repositoryId,
      status: "PENDING"
    }))
  });

  await prisma.removalRequest.createMany({
    data: removalTargets.map((target) => ({
      githubUserId: target.githubUserId,
      repositoryId: target.repositoryId,
      status: "PENDING",
      requestedBy,
      reason: reason ?? `Offboarding ${employee.fullName}`
    }))
  });

  await recordAuditEvent({
    actionType: "OFFBOARDING_JOB_CREATED",
    entityType: "offboarding_jobs",
    entityId: job.id,
    performedBy: requestedBy,
    details: {
      employeeId: employee.id,
      repositoriesTotal: repositoriesById.size,
      removalTargets: removalTargets.length
    }
  });

  return prisma.offboardingJob.findUnique({
    where: { id: job.id },
    include: {
      employee: true,
      items: {
        include: {
          repository: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });
}

export async function createBulkOffboardingBatch(
  employeeIds: string[],
  requestedBy = "admin",
  reason?: string | null
) {
  const uniqueEmployeeIds = Array.from(
    new Set(employeeIds.map((employeeId) => employeeId.trim()).filter((employeeId) => Boolean(employeeId)))
  );

  if (uniqueEmployeeIds.length === 0) {
    throw new Error("Select at least one employee.");
  }

  const employees = await prisma.employee.findMany({
    where: {
      id: {
        in: uniqueEmployeeIds
      }
    },
    include: {
      githubUsers: {
        include: {
          repositoryAccess: {
            include: {
              repository: true
            }
          }
        }
      }
    },
    orderBy: {
      fullName: "asc"
    }
  });

  if (employees.length === 0) {
    throw new Error("No matching employees were found.");
  }

  const batch = await prisma.bulkOffboardingBatch.create({
    data: {
      requestedBy,
      reason: reason ?? null,
      status: "PENDING_APPROVAL"
    }
  });

  await prisma.bulkOffboardingBatchItem.createMany({
    data: employees.map((employee) => ({
      bulkOffboardingBatchId: batch.id,
      employeeId: employee.id,
      status: "PENDING"
    }))
  });

  const approvalRequest = await createApprovalRequest({
    requestType: "BULK_OFFBOARDING",
    referenceId: batch.id,
    requestedBy
  });

  await prisma.bulkOffboardingBatch.update({
    where: { id: batch.id },
    data: {
      approvalRequestId: approvalRequest.id
    }
  });

  await recordAuditEvent({
    actionType: "BULK_OFFBOARDING_BATCH_CREATED",
    entityType: "bulk_offboarding_batches",
    entityId: batch.id,
    performedBy: requestedBy,
    details: {
      employeeIds: employees.map((employee) => employee.id),
      employeeCount: employees.length,
      reason: reason ?? null,
      approvalRequestId: approvalRequest.id
    }
  });

  return prisma.bulkOffboardingBatch.findUnique({
    where: { id: batch.id },
    include: {
      approvalRequest: true,
      items: {
        include: {
          employee: true,
          offboardingJob: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });
}

export async function executeOffboardingJob(jobId: string, executedBy = "admin") {
  const job = await prisma.offboardingJob.findUnique({
    where: { id: jobId },
    include: {
      employee: {
        include: {
          githubUsers: {
            include: {
              repositoryAccess: {
                include: {
                  repository: true
                }
              }
            }
          }
        }
      },
      items: {
        include: {
          repository: true
        }
      }
    }
  });

  if (!job) {
    throw new Error("Offboarding job not found.");
  }

  if (!job.employee) {
    throw new Error("This offboarding job is not attached to an employee.");
  }

  let repositoriesProcessed = 0;
  let repositoriesFailed = 0;

  await prisma.offboardingJob.update({
    where: { id: job.id },
    data: {
      status: "EXECUTING",
      startedAt: job.startedAt ?? new Date()
    }
  });

  for (const item of job.items) {
    if (!item.repository) {
      repositoriesFailed += 1;
      await prisma.offboardingJobItem.update({
        where: { id: item.id },
        data: {
          status: "FAILED",
          errorMessage: "Repository data is missing for this job item."
        }
      });
      continue;
    }

    const repositoryAccesses = job.employee.githubUsers.flatMap((githubUser) =>
      githubUser.repositoryAccess.filter((access) => access.repositoryId === item.repositoryId).map((access) => ({ githubUser, access }))
    );

    if (repositoryAccesses.length === 0) {
      await prisma.offboardingJobItem.update({
        where: { id: item.id },
        data: {
          status: "SUCCESS"
        }
      });
      repositoriesProcessed += 1;
      continue;
    }

    let itemFailed = false;

    for (const { githubUser, access } of repositoryAccesses) {
      try {
        await prisma.removalRequest.updateMany({
          where: {
            githubUserId: githubUser.id,
            repositoryId: access.repositoryId,
            status: "PENDING"
          },
          data: {
            status: "EXECUTING"
          }
        });

        const { owner, repo } = getOwnerAndRepo(access.repository.fullName);
        await githubClient.removeCollaborator(owner, repo, githubUser.githubUsername);

        await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
          await tx.repositoryAccess.deleteMany({
            where: {
              repositoryId: access.repositoryId,
              githubUserId: githubUser.id
            }
          });

          await detachGitHubUserIfInactive(tx, githubUser.id);

          await tx.removalRequest.updateMany({
            where: {
              githubUserId: githubUser.id,
              repositoryId: access.repositoryId,
              status: "EXECUTING"
            },
            data: {
              status: "EXECUTED",
              executedAt: new Date()
            }
          });
        });
      } catch (error) {
        if (isGithubNotFoundError(error)) {
          await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
            await tx.repositoryAccess.deleteMany({
              where: {
                repositoryId: access.repositoryId,
                githubUserId: githubUser.id
              }
            });

            await detachGitHubUserIfInactive(tx, githubUser.id);

            await tx.removalRequest.updateMany({
              where: {
                githubUserId: githubUser.id,
                repositoryId: access.repositoryId,
                status: {
                  in: ["PENDING", "EXECUTING"]
                }
              },
              data: {
                status: "EXECUTED",
                executedAt: new Date()
              }
            });
          });

          continue;
        }

        itemFailed = true;
        repositoriesFailed += 1;

        await prisma.removalRequest.updateMany({
          where: {
            githubUserId: githubUser.id,
            repositoryId: access.repositoryId,
            status: {
              in: ["PENDING", "EXECUTING"]
            }
          },
          data: {
            status: "FAILED"
          }
        });

        await prisma.offboardingJobItem.update({
          where: { id: item.id },
          data: {
            status: "FAILED",
            errorMessage: error instanceof Error ? error.message : "Unknown removal error"
          }
        });
      }
    }

    if (!itemFailed) {
      await prisma.offboardingJobItem.update({
        where: { id: item.id },
        data: {
          status: "SUCCESS",
          errorMessage: null
        }
      });
      repositoriesProcessed += 1;
    }
  }

  const finalizedStatus = repositoriesFailed > 0 ? (repositoriesProcessed > 0 ? "PARTIAL_SUCCESS" : "FAILED") : "EXECUTED";

  const updatedJob = await prisma.offboardingJob.update({
    where: { id: job.id },
    data: {
      status: finalizedStatus,
      completedAt: new Date(),
      repositoriesProcessed,
      repositoriesFailed
    },
    include: {
      employee: true,
      items: {
        include: {
          repository: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });

  await recordAuditEvent({
    actionType: finalizedStatus === "EXECUTED" ? "OFFBOARDING_JOB_EXECUTED" : "OFFBOARDING_JOB_PARTIAL_FAILURE",
    entityType: "offboarding_jobs",
    entityId: job.id,
    performedBy: executedBy,
    details: {
      employeeId: job.employee.id,
      repositoriesProcessed,
      repositoriesFailed,
      status: finalizedStatus
    }
  });

  return updatedJob;
}

export async function executeBulkOffboardingBatch(batchId: string, executedBy = "admin") {
  const batch = await prisma.bulkOffboardingBatch.findUnique({
    where: { id: batchId },
    include: {
      approvalRequest: true,
      items: {
        include: {
          employee: {
            include: {
              githubUsers: {
                include: {
                  repositoryAccess: {
                    include: {
                      repository: true
                    }
                  }
                }
              }
            }
          },
          offboardingJob: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });

  if (!batch) {
    throw new Error("Bulk offboarding batch not found.");
  }

  if (batch.status === "EXECUTED") {
    return batch;
  }

  await prisma.bulkOffboardingBatch.update({
    where: { id: batch.id },
    data: {
      status: "EXECUTING",
      executedBy
    }
  });

  let succeeded = 0;
  let failed = 0;

  for (const item of batch.items) {
    if (!item.employee) {
      failed += 1;
      await prisma.bulkOffboardingBatchItem.update({
        where: { id: item.id },
        data: {
          status: "FAILED",
          errorMessage: "Employee data is missing for this batch item."
        }
      });
      continue;
    }

    try {
      const offboardingJob = await createOffboardingJob(item.employee.id, executedBy, batch.reason ?? undefined);
      if (!offboardingJob) {
        throw new Error("Failed to create offboarding job for bulk batch item.");
      }
      const executedJob = await executeOffboardingJob(offboardingJob.id, executedBy);

      await prisma.bulkOffboardingBatchItem.update({
        where: { id: item.id },
        data: {
          status: executedJob.status ?? "EXECUTED",
          offboardingJobId: executedJob.id,
          errorMessage: executedJob.status === "EXECUTED" ? null : executedJob.status
        }
      });

      if (executedJob.status === "EXECUTED") {
        succeeded += 1;
      } else {
        failed += 1;
      }
    } catch (error) {
      failed += 1;
      await prisma.bulkOffboardingBatchItem.update({
        where: { id: item.id },
        data: {
          status: "FAILED",
          errorMessage: error instanceof Error ? error.message : "Unknown bulk offboarding error"
        }
      });
    }
  }

  const status = failed > 0 ? (succeeded > 0 ? "PARTIAL_SUCCESS" : "FAILED") : "EXECUTED";

  const updatedBatch = await prisma.bulkOffboardingBatch.update({
    where: { id: batch.id },
    data: {
      status,
      executedAt: new Date(),
      executedBy
    },
    include: {
      approvalRequest: true,
      items: {
        include: {
          employee: true,
          offboardingJob: true
        },
        orderBy: {
          createdAt: "asc"
        }
      }
    }
  });

  await recordAuditEvent({
    actionType: status === "EXECUTED" ? "BULK_OFFBOARDING_BATCH_EXECUTED" : "BULK_OFFBOARDING_BATCH_PARTIAL_FAILURE",
    entityType: "bulk_offboarding_batches",
    entityId: batch.id,
    performedBy: executedBy,
    details: {
      approvalRequestId: batch.approvalRequest?.id ?? null,
      succeeded,
      failed,
      status
    }
  });

  return updatedBatch;
}

export async function createRemovalRequest(input: {
  githubUserId: string;
  repositoryId: string;
  requestedBy?: string | null;
  reason?: string | null;
}) {
  const request = await prisma.removalRequest.create({
    data: {
      githubUserId: input.githubUserId,
      repositoryId: input.repositoryId,
      status: "PENDING",
      requestedBy: input.requestedBy ?? "admin",
      reason: input.reason ?? null
    },
    include: {
      githubUser: true,
      repository: true
    }
  });

  await recordAuditEvent({
    actionType: "REMOVAL_REQUEST_CREATED",
    entityType: "removal_requests",
    entityId: request.id,
    performedBy: input.requestedBy ?? "admin",
    details: {
      githubUserId: request.githubUserId,
      repositoryId: request.repositoryId,
      reason: request.reason
    }
  });

  return request;
}

export async function executeRemovalRequest(removalRequestId: string, executedBy = "admin") {
  const request = await prisma.removalRequest.findUnique({
    where: { id: removalRequestId },
    include: {
      githubUser: true,
      repository: true
    }
  });

  if (!request) {
    throw new Error("Removal request not found.");
  }

  if (!request.githubUser || !request.repository) {
    throw new Error("Removal request is missing GitHub user or repository data.");
  }

  const githubUser = request.githubUser;
  const repository = request.repository;

  await prisma.removalRequest.update({
    where: { id: request.id },
    data: {
      status: "EXECUTING"
    }
  });

  try {
    const { owner, repo } = getOwnerAndRepo(repository.fullName);
    await githubClient.removeCollaborator(owner, repo, githubUser.githubUsername);

    await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
      await tx.repositoryAccess.deleteMany({
        where: {
          repositoryId: request.repositoryId ?? undefined,
          githubUserId: request.githubUserId ?? undefined
        }
      });

      await detachGitHubUserIfInactive(tx, githubUser.id);

      await tx.removalRequest.update({
        where: { id: request.id },
        data: {
          status: "EXECUTED",
          executedAt: new Date()
        }
      });
    });

    await recordAuditEvent({
      actionType: "REMOVAL_REQUEST_EXECUTED",
      entityType: "removal_requests",
      entityId: request.id,
      performedBy: executedBy,
        details: {
        githubUserId: githubUser.id,
        repositoryId: repository.id
      }
    });

    return prisma.removalRequest.findUnique({
      where: { id: request.id },
      include: {
        githubUser: true,
        repository: true
      }
    });
  } catch (error) {
    if (isGithubNotFoundError(error)) {
      await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
        await tx.repositoryAccess.deleteMany({
          where: {
            repositoryId: request.repositoryId ?? undefined,
            githubUserId: request.githubUserId ?? undefined
          }
        });

        await detachGitHubUserIfInactive(tx, githubUser.id);

        await tx.removalRequest.update({
          where: { id: request.id },
          data: {
            status: "EXECUTED",
            executedAt: new Date()
          }
        });
      });

      await recordAuditEvent({
        actionType: "REMOVAL_REQUEST_EXECUTED",
        entityType: "removal_requests",
        entityId: request.id,
        performedBy: executedBy,
        details: {
          githubUserId: githubUser.id,
          repositoryId: repository.id,
          alreadyRemoved: true
        }
      });

      return prisma.removalRequest.findUnique({
        where: { id: request.id },
        include: {
        githubUser: true,
        repository: true
      }
    });
  }

    await prisma.removalRequest.update({
      where: { id: request.id },
      data: {
        status: "FAILED"
      }
    });

    await recordAuditEvent({
      actionType: "REMOVAL_REQUEST_FAILED",
      entityType: "removal_requests",
      entityId: request.id,
      performedBy: executedBy,
        details: {
        githubUserId: githubUser.id,
        repositoryId: repository.id,
        error: error instanceof Error ? error.message : "Unknown removal error"
      }
    });

    throw error;
  }
}

export async function removeEmployeeAccess(employeeId: string, executedBy = "admin", reason?: string | null) {
  const employee = await prisma.employee.findUnique({
    where: { id: employeeId },
    include: {
      githubUsers: {
        include: {
          repositoryAccess: {
            include: {
              repository: true
            }
          }
        }
      }
    }
  });

  if (!employee) {
    throw new Error("Employee not found.");
  }

  const removalTargets = employee.githubUsers.flatMap((githubUser) =>
    githubUser.repositoryAccess.map((access) => ({
      githubUserId: githubUser.id,
      githubUsername: githubUser.githubUsername,
      repositoryId: access.repositoryId,
      repositoryFullName: access.repository.fullName
    }))
  );

  if (removalTargets.length === 0) {
    return {
      employeeId: employee.id,
      employeeName: employee.fullName,
      removed: 0,
      alreadyClear: true
    };
  }

  let removed = 0;

  for (const target of removalTargets) {
    try {
      const { owner, repo } = getOwnerAndRepo(target.repositoryFullName);
      await githubClient.removeCollaborator(owner, repo, target.githubUsername);
    } catch (error) {
      if (!isGithubNotFoundError(error)) {
        throw error;
      }
    }

    await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
      await tx.repositoryAccess.deleteMany({
        where: {
          repositoryId: target.repositoryId,
          githubUserId: target.githubUserId
        }
      });

      await detachGitHubUserIfInactive(tx, target.githubUserId);

      await tx.removalRequest.create({
        data: {
          githubUserId: target.githubUserId,
          repositoryId: target.repositoryId,
          status: "EXECUTED",
          requestedBy: executedBy,
          reason: reason ?? `Immediate removal for ${employee.fullName}`,
          executedAt: new Date()
        }
      });
    });

    removed += 1;
  }

  await recordAuditEvent({
    actionType: "EMPLOYEE_ACCESS_REMOVED",
    entityType: "employees",
    entityId: employee.id,
    performedBy: executedBy,
    details: {
      employeeId: employee.id,
      employeeName: employee.fullName,
      removed,
      reason: reason ?? null
    }
  });

  return {
    employeeId: employee.id,
    employeeName: employee.fullName,
    removed
  };
}
