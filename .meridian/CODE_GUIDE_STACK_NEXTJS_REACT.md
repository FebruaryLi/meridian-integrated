<CODE_GUIDE_STACK_NEXTJS_REACT>
# Stack Guide - Next.js/React

> Supplements CODE_GUIDE.md for Next.js + React projects.

## Components
- Keep components focused; extract logic to hooks when it aids clarity.
- Use explicit prop interfaces; mark optional vs required clearly.
- Prefer composition over inheritance; use children and render props.

## Server vs Client
- Default to Server Components; add `use client` only when browser APIs or state are needed.
- Fetch data on the server by default; use client fetching when truly client-only.
- Document runtime choice per route.

## Data & State
- Use a data-fetching library (e.g., TanStack Query, SWR) for remote state.
- Store only necessary local state; derive values where possible.
- For forms, use schema validation (e.g., Zod) colocated with the form.

## Routing & Data Flow
- Use App Router with nested layouts; colocate components with routes.
- Avoid data-fetching waterfalls; stream above-the-fold content first.
- Use Server Actions for mutations; return typed domain results.

## Styling
- Pick one approach (CSS Modules, Tailwind, or CSS-in-JS) and stay consistent.
- Use design tokens (CSS variables) for colors, spacing, typography.

## Performance
- Use `next/image` for images with proper dimensions.
- Code-split heavy widgets with `dynamic()`.
- Profile before adding memoization; prefer component boundaries first.

## Accessibility
- Use semantic HTML and proper labeling for inputs.
- Include automated checks (e.g., axe) on key flows.
- Ensure keyboard navigation works for all interactive elements.

## Error Handling
- Implement route-level `error.tsx` and `not-found.tsx`.
- Show users recovery options and support paths.
- Include correlation IDs in error pages for debugging.

## TypeScript
- Enable `strict` mode; treat type errors as build blockers.
- Enable additional strict flags for production: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`.
</CODE_GUIDE_STACK_NEXTJS_REACT>
