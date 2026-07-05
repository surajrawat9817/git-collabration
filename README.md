# Git Collaborator Access Manager

Single Next.js application for repository visibility, collaborator discovery, and employee mapping.

## Stack

- Next.js App Router
- TypeScript
- Prisma
- PostgreSQL
- TailwindCSS

## Database

The database is expected to run in Docker via `docker-compose.yml`.

```bash
docker compose up -d postgres
```

## Setup

1. Copy `.env.example` to `.env`
2. Set `DATABASE_URL`, `GITHUB_PAT`, `GITHUB_OWNER`, `SESSION_SECRET`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD`
3. Install dependencies
4. Run `npm run prisma:generate` or Prisma db push/migrate
5. Start the dev server

## Scripts

- `npm run dev`
- `npm run prisma:generate`
- `npm run db:push`
- `npm run prisma:studio`
- `npm run seed`
