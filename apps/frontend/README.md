# Ellory — Frontend

Next.js 16 app that displays the Ellory project list and per-project timeline UI.

See the [root README](../../README.md) for full setup instructions.

## Running locally

```bash
# From repo root
pnpm dev
# Frontend starts on http://localhost:3000

# Or directly
pnpm --filter web dev
```

## Scripts

| Command | What it does |
|---|---|
| `pnpm dev` | Start dev server on port 3000 |
| `pnpm build` | Production build |
| `pnpm lint` | ESLint |
| `pnpm check-types` | TypeScript type check |

## Structure

```
app/
├── components/
│   └── GenerateForm.tsx   # Idea submission form (client component)
├── lib/
│   ├── actions.ts         # Server actions (generate)
│   ├── api.ts             # Backend API client
│   └── types.ts           # Shared TypeScript types
├── projects/[id]/
│   └── page.tsx           # Project timeline page
├── layout.tsx
└── page.tsx               # Project list + generate form
```
