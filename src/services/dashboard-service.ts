import { prisma } from "@/lib/prisma";

export type DashboardOverview = {
  repositories: number;
  collaborators: number;
  mappedUsers: number;
  syncJobs: number;
  lastSyncJob: { createdAt: Date } | null;
  recentJobs: Array<{
    id: string;
    status: string;
    repositoriesScanned: number;
    collaboratorsFound: number;
    errorCount: number;
    createdAt: Date;
  }>;
  databaseReady: boolean;
  databaseNotice: string | null;
};

const emptyOverview: DashboardOverview = {
  repositories: 0,
  collaborators: 0,
  mappedUsers: 0,
  syncJobs: 0,
  lastSyncJob: null,
  recentJobs: [],
  databaseReady: true,
  databaseNotice: null
};

function isPrismaInitializationError(error: unknown) {
  return error instanceof Error && error.name === "PrismaClientInitializationError";
}

export async function getDashboardOverview(): Promise<DashboardOverview> {
  try {
    const [repositories, collaborators, mappedUsers, syncJobs, lastSyncJob] = await Promise.all([
      prisma.repository.count(),
      prisma.githubUser.count({ where: { repositoryAccess: { some: {} } } }),
      prisma.githubUser.count({
        where: {
          employeeId: { not: null },
          repositoryAccess: { some: {} }
        }
      }),
      prisma.syncJob.count(),
      prisma.syncJob.findFirst({
        orderBy: { createdAt: "desc" }
      })
    ]);

    const recentJobs = await prisma.syncJob.findMany({
      orderBy: { createdAt: "desc" },
      take: 5
    });

    return {
      repositories,
      collaborators,
      mappedUsers,
      syncJobs,
      lastSyncJob,
      recentJobs,
      databaseReady: true,
      databaseNotice: null
    };
  } catch (error) {
    if (!isPrismaInitializationError(error)) {
      throw error;
    }

    console.warn("Dashboard overview could not load because the database is unavailable.", error);

    return {
      ...emptyOverview,
      databaseReady: false,
      databaseNotice: "Database unavailable. Start PostgreSQL at localhost:5433 to load live dashboard data."
    };
  }
}
