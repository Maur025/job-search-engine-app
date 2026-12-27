# Job Search Engine: client

React Router application in framework mode, with server-side rendering. The user interface is in Spanish.

## Setup

```bash
pnpm install
```

## Development

```bash
pnpm dev
```

The app runs at `http://localhost:5173`.

## Production build

```bash
pnpm build
pnpm start   # serves the build at http://localhost:3000
```

## Quality checks

```bash
pnpm lint           # lint; warnings also fail
pnpm lint:fix       # fix lint issues
pnpm format         # format, including import order
pnpm format:check   # check formatting
pnpm typecheck      # generate route types and run tsc
```

## Tests

Vitest is configured, but there are no tests yet, so `pnpm test` exits with an error.
