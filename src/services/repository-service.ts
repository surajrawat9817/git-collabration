import { prisma } from "@/lib/prisma";

export type RepositoryVisibilityFilter = "all" | "public" | "private";

export async function listRepositories(search = "", visibility: RepositoryVisibilityFilter = "all") {
  return prisma.repository.findMany({
    where: {
      ...(search
        ? {
            OR: [
              { name: { contains: search, mode: "insensitive" } },
              { fullName: { contains: search, mode: "insensitive" } }
            ]
          }
        : {}),
      ...(visibility !== "all"
        ? {
            visibility
          }
        : {})
    },
    orderBy: [{ isActive: "desc" }, { updatedAt: "desc" }]
  });
}

export async function getRepositoryMetrics() {
  const [repositories, collaborators, accessRows, syncJobs, activeJobs] = await Promise.all([
    prisma.repository.count(),
    prisma.githubUser.count(),
    prisma.repositoryAccess.count(),
    prisma.syncJob.count(),
    prisma.syncJob.findFirst({
      orderBy: { createdAt: "desc" }
    })
  ]);

  return {
    repositories,
    collaborators,
    accessRows,
    syncJobs,
    lastSyncJob: activeJobs
  };
}

export async function listRepositoryAccess(repositoryId: string) {
  return prisma.repositoryAccess.findMany({
    where: { repositoryId },
    include: {
      githubUser: true
    },
    orderBy: {
      githubUser: {
        githubUsername: "asc"
      }
    }
  });
}

export async function getRepositoryById(id: string) {
  return prisma.repository.findUnique({
    where: { id },
    include: {
      repositoryAccess: {
        include: {
          githubUser: {
            include: {
              employee: true
            }
          }
        }
      }
    }
  });
}

export async function getRepositoryByIdentifier(identifier: string) {
  const numericId = /^\d+$/.test(identifier) ? BigInt(identifier) : null;

  return prisma.repository.findFirst({
    where: numericId
      ? {
          OR: [{ id: identifier }, { githubRepoId: numericId }]
        }
      : {
          id: identifier
        },
    include: {
      repositoryAccess: {
        include: {
          githubUser: {
            include: {
              employee: true
            }
          }
        }
      }
    }
  });
}
