import { Prisma } from "@prisma/client";
import { githubClient, type GitHubCollaborator, type GitHubPermission } from "@/services/github/client";
import { prisma } from "@/lib/prisma";
import { ensureApplicationInitialized } from "@/lib/bootstrap";
import { recordAuditEvent } from "@/services/audit-service";

type GitHubRepoSnapshot = Awaited<ReturnType<typeof githubClient.getRepositories>>[number];

export async function runSync(initiatedBy = "admin") {
  await ensureApplicationInitialized();

  const runningJob = await prisma.syncJob.findFirst({
    where: { status: "RUNNING" }
  });

  if (runningJob) {
    throw new Error("A sync is already in progress.");
  }

  const syncJob = await prisma.syncJob.create({
    data: {
      initiatedBy,
      startedAt: new Date(),
      status: "RUNNING"
    }
  });

  await recordAuditEvent({
    actionType: "SYNC_STARTED",
    entityType: "sync_jobs",
    entityId: syncJob.id,
    performedBy: initiatedBy,
    details: {}
  });

  let repositoriesScanned = 0;
  let collaboratorsFound = 0;
  let errorCount = 0;
  let hasPartialFailure = false;
  const fetchedRepos = await githubClient.getRepositories();
  const seenGithubRepoIds = new Set<number>();

  for (const repo of fetchedRepos) {
    repositoriesScanned += 1;
    seenGithubRepoIds.add(repo.id);

    try {
      const collaborators = await githubClient.getCollaborators(repo.owner.login, repo.name);
      collaboratorsFound += collaborators.length;
      const collaboratorSnapshots: Array<{
        collaborator: GitHubCollaborator;
        permission: GitHubPermission;
      }> = [];

      for (const collaborator of collaborators) {
        const permission = await githubClient.getCollaboratorPermission(repo.owner.login, repo.name, collaborator.login);
        collaboratorSnapshots.push({ collaborator, permission });
      }

      await prisma.$transaction(async (tx: Prisma.TransactionClient) => {
        const repositoryRecord = await tx.repository.upsert({
          where: { githubRepoId: BigInt(repo.id) },
          update: {
            name: repo.name,
            fullName: repo.full_name,
            description: repo.description,
            liveUrl: repo.homepage?.trim() || null,
            visibility: repo.visibility,
            defaultBranch: repo.default_branch,
            archived: repo.archived,
            isActive: true,
            lastSyncedAt: new Date()
          },
          create: {
            githubRepoId: BigInt(repo.id),
            name: repo.name,
            fullName: repo.full_name,
            description: repo.description,
            liveUrl: repo.homepage?.trim() || null,
            visibility: repo.visibility,
            defaultBranch: repo.default_branch,
            archived: repo.archived,
            isActive: true,
            lastSyncedAt: new Date()
          }
        });

        await tx.repositoryAccess.deleteMany({
          where: {
            repositoryId: repositoryRecord.id
          }
        });

        for (const snapshot of collaboratorSnapshots) {
          const { collaborator, permission } = snapshot;
          if (permission === "none") {
            continue;
          }

          const githubUser = await tx.githubUser.upsert({
            where: { githubUsername: collaborator.login },
            update: {
              githubId: BigInt(collaborator.id),
              githubProfileUrl: collaborator.html_url
            },
            create: {
              githubId: BigInt(collaborator.id),
              githubUsername: collaborator.login,
              githubProfileUrl: collaborator.html_url
            }
          });

          await tx.repositoryAccess.create({
            data: {
              repositoryId: repositoryRecord.id,
              githubUserId: githubUser.id,
              permission,
              source: "direct",
              syncedAt: new Date()
            }
          });
        }

        await tx.syncJobDetail.create({
          data: {
            syncJobId: syncJob.id,
            repositoryId: repositoryRecord.id,
            status: "SUCCESS"
          }
        });
      });
    } catch (error) {
      hasPartialFailure = true;
      errorCount += 1;

      await prisma.syncJobDetail.create({
        data: {
          syncJobId: syncJob.id,
          status: "FAILED",
          errorMessage: error instanceof Error ? error.message : "Unknown sync error"
        }
      });
    }
  }

  const missingRepositories: Array<{ id: string }> =
    seenGithubRepoIds.size === 0
      ? await prisma.repository.findMany({
          select: { id: true }
        })
      : await prisma.repository.findMany({
          select: { id: true },
          where: {
            githubRepoId: {
              notIn: Array.from(seenGithubRepoIds).map((value) => BigInt(value))
            }
          }
        });

  if (missingRepositories.length > 0) {
    await prisma.repository.updateMany({
      where: {
          id: { in: missingRepositories.map((repository) => repository.id) }
        },
        data: {
          isActive: false
      }
    });
  }

  const status = hasPartialFailure
    ? repositoriesScanned > 0
      ? "PARTIAL_SUCCESS"
      : "FAILED"
    : "SUCCESS";

  await prisma.syncJob.update({
    where: { id: syncJob.id },
    data: {
      completedAt: new Date(),
      status,
      repositoriesScanned,
      collaboratorsFound,
      errorCount,
      errorMessage: errorCount > 0 ? "One or more repositories failed during sync." : null
    }
  });

  await recordAuditEvent({
    actionType: status === "SUCCESS" ? "SYNC_COMPLETED" : "SYNC_FAILED",
    entityType: "sync_jobs",
    entityId: syncJob.id,
    performedBy: initiatedBy,
    details: {
      repositoriesScanned,
      collaboratorsFound,
      errorCount,
      status
    }
  });

  return {
    success: status === "SUCCESS",
    repositoriesProcessed: repositoriesScanned,
    collaboratorsProcessed: collaboratorsFound,
    errors: errorCount,
    status
  };
}

export async function getSyncJobs() {
  return prisma.syncJob.findMany({
    orderBy: {
      createdAt: "desc"
    },
    take: 20
  });
}
