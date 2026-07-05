import { prisma } from "@/lib/prisma";

function normalizeEmail(email?: string | null) {
  const trimmedEmail = email?.trim();
  return trimmedEmail ? trimmedEmail.toLowerCase() : null;
}

async function assertUniqueEmail(email: string, employeeId?: string) {
  const existingEmployee = await prisma.employee.findFirst({
    where: {
      email: {
        equals: email,
        mode: "insensitive"
      },
      ...(employeeId ? { id: { not: employeeId } } : {})
    },
    select: {
      id: true
    }
  });

  if (existingEmployee) {
    throw new Error("An employee with this email already exists.");
  }
}

export async function listEmployees(search = "") {
  return prisma.employee.findMany({
    where: search
      ? {
          OR: [
            { fullName: { contains: search, mode: "insensitive" } },
            { email: { contains: search, mode: "insensitive" } }
          ]
        }
      : undefined,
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
      createdAt: "desc"
    }
  });
}

export async function getEmployeeById(id: string) {
  return prisma.employee.findUnique({
    where: { id },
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
}

export async function createEmployee(input: {
  fullName: string;
  email?: string | null;
  department?: string | null;
  notes?: string | null;
}) {
  const email = normalizeEmail(input.email);

  if (email) {
    await assertUniqueEmail(email);
  }

  return prisma.employee.create({
    data: {
      fullName: input.fullName,
      email,
      department: input.department ?? null,
      notes: input.notes ?? null
    }
  });
}

export async function updateEmployee(
  id: string,
  input: {
    fullName?: string;
    email?: string | null;
    department?: string | null;
    notes?: string | null;
    isActive?: boolean;
  }
) {
  const email = input.email !== undefined ? normalizeEmail(input.email) : undefined;

  if (email) {
    await assertUniqueEmail(email, id);
  }

  return prisma.employee.update({
    where: { id },
    data: {
      ...(input.fullName ? { fullName: input.fullName } : {}),
      ...(input.email !== undefined ? { email } : {}),
      ...(input.department !== undefined ? { department: input.department } : {}),
      ...(input.notes !== undefined ? { notes: input.notes } : {}),
      ...(input.isActive !== undefined ? { isActive: input.isActive } : {})
    }
  });
}

export async function deleteEmployee(id: string) {
  return prisma.employee.delete({
    where: { id }
  });
}

export async function mapGithubUserToEmployee(githubUserId: string, employeeId: string | null) {
  return prisma.githubUser.update({
    where: { id: githubUserId },
    data: {
      employeeId
    }
  });
}
