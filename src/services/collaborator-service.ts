import { prisma } from "@/lib/prisma";

export async function listCollaborators(search = "") {
  return prisma.githubUser.findMany({
    where: {
      repositoryAccess: {
        some: {}
      },
      ...(search
        ? {
            OR: [
              {
                githubUsername: {
                  contains: search,
                  mode: "insensitive"
                }
              },
              {
                employee: {
                  OR: [
                    {
                      email: {
                        contains: search,
                        mode: "insensitive"
                      }
                    },
                    {
                      fullName: {
                        contains: search,
                        mode: "insensitive"
                      }
                    }
                  ]
                }
              }
            ]
          }
        : {})
    },
    include: {
      employee: true,
      repositoryAccess: {
        include: {
          repository: true
        }
      }
    },
    orderBy: {
      githubUsername: "asc"
    }
  });
}
