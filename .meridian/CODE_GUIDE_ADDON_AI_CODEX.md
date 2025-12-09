<CODE_GUIDE_ADDON_AI_CODEX>
# Code Guide Addon - AI/Codex Optimization

> Supplements CODE_GUIDE.md for AI-assisted development with Claude/Codex.

## Context Management

### File References
- Use @file references to include relevant context in prompts.
- Reference task context files: `@.meridian/tasks/TASK-###/TASK-###-context.md`
- Keep referenced files under 500 lines for token efficiency.
- Include only files directly relevant to the change.

### Context Window Optimization
- Prioritize: interface/type definitions > test cases > error messages > implementation
- Exclude from context: generated files, node_modules, build artifacts, lock files
- For large files, include only the relevant sections (specific functions/classes)
- Use type definitions instead of full implementations when sufficient

### Token Efficiency
- Request specific output format (diff, code block, file path)
- Ask for explanation only when needed
- Prefer targeted edits over full file rewrites
- Summarize large contexts; include only relevant portions

---

## Change Structure

### Atomic Changes
- Request one logical change per interaction
- Break large features into small, testable increments
- Each change should be independently verifiable and revertible

### Clear Instructions
- State the goal, not just the action ("implement user auth" vs "edit auth.ts")
- Include acceptance criteria in the request
- Specify constraints: performance requirements, security considerations, compatibility needs
- List files that should/shouldn't be modified

### Verification Steps
- Always run tests after AI-generated changes
- Review diffs before committing; AI may introduce subtle bugs
- Check for: unused imports, missing error handling, hardcoded values, hallucinated APIs
- Verify imports match actual available modules

---

## Codex-Wrapper Integration

### Session Management
- Resume sessions for related work (uses Last Session ID from task context)
- Start fresh sessions for unrelated changes
- Session IDs are tracked in task context files automatically
- Use session resume for iterative refinement of the same feature

### Task Content Format
When codex-executor is enabled, format task content as:
```
@path/to/context.md

Apply the following edit to path/to/file.ext:

Replace:
[original code]

With:
[new code]

Ensure tests pass after the change.
```

### Coverage Requirements
- Maintain coverage above threshold (default: 90%)
- If coverage drops, add tests before proceeding
- Configure via `coverage_threshold` in `.meridian/config.yaml`

---

## Prompt Patterns

### Bug Fix Template
```
Bug: [clear description of the issue]
Reproduction: [steps or test case that fails]
Expected: [correct behavior]
Actual: [current incorrect behavior]

Relevant files:
- @path/to/buggy/file.ts
- @path/to/related/types.ts

Constraints: [backward compatibility, performance, etc.]
```

### New Feature Template
```
Feature: [feature name]

Acceptance criteria:
- [ ] criterion 1
- [ ] criterion 2
- [ ] criterion 3

Context files:
- @path/to/related/module.ts
- @path/to/types.ts
- @path/to/existing/similar/feature.ts

Constraints:
- Performance: [requirements]
- Security: [considerations]
- Compatibility: [requirements]
```

### Refactor Template
```
Refactor: [what to improve - clarity, performance, maintainability]

Current state: @path/to/current.ts
Goal: [target state - cleaner structure, better performance, simpler API]

Constraints:
- Must preserve existing behavior (all tests must pass)
- Must maintain public API compatibility
- [other constraints]
```

---

## Safety Patterns

### Review AI Changes
Before accepting any AI-generated code:
- Verify imports match actual available modules
- Check error handling covers failure modes
- Confirm no hardcoded secrets, URLs, or credentials
- Validate API usage matches documentation
- Test edge cases not explicitly covered in prompts

### AI Hallucination Checks
Common hallucination patterns to watch for:
- Methods/functions that don't exist in the library
- Incorrect function signatures or parameters
- Outdated API patterns from older library versions
- Non-existent npm packages or modules
- Fabricated configuration options

### Incremental Integration
- Apply changes in small batches
- Run tests after each batch
- Roll back on failures; don't compound errors
- Commit working increments before proceeding

### Human Checkpoints
Require human review for:
- Security-sensitive code (auth, crypto, input validation)
- Database migrations and schema changes
- External API integrations
- Infrastructure and deployment changes
- Code that handles financial transactions or PII

### Documentation
- Document AI-generated code in commit messages
- Use `Co-Authored-By: Claude <noreply@anthropic.com>` for AI contributions
- Note any assumptions made during generation
- Record prompt patterns that produced good results in memory.jsonl

---

## Anti-Patterns to Avoid

### Context Anti-Patterns
- Including entire codebase in context (token waste)
- Not including type definitions (causes hallucinations)
- Referencing outdated documentation
- Including unrelated files "just in case"

### Instruction Anti-Patterns
- Vague requests: "make it better" (too open-ended)
- Multiple unrelated changes in one request
- Missing acceptance criteria
- Not specifying constraints

### Verification Anti-Patterns
- Trusting AI output without running tests
- Skipping code review for "simple" changes
- Ignoring type errors in AI-generated code
- Not checking for security implications
</CODE_GUIDE_ADDON_AI_CODEX>
