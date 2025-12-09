<CODE_GUIDE_STACK_SWIFT_SWIFTUI>
# Stack Guide - Swift/SwiftUI (iOS 17+)

> Supplements CODE_GUIDE.md for Swift/SwiftUI iOS projects using TCA architecture.

## Swift Language
- Enable strict concurrency checking (`SWIFT_STRICT_CONCURRENCY = complete`).
- Use Swift 5.9+ features: macros, parameter packs where beneficial.
- Prefer value types (struct/enum) over reference types (class).
- Use `@frozen` for stable public enums in library code.
- Avoid force unwrapping; use `guard let` or `if let` for optionals.

## SwiftUI Views
- Keep views focused; extract subviews when logic becomes complex.
- Use `@ViewBuilder` for conditional view construction.
- Prefer computed properties over methods for derived view state.
- Use `LazyVStack`/`LazyHStack` for long scrollable lists.
- Avoid heavy computation in view body; move to reducer or view model.

## State Management (TCA)
- All state lives in the Reducer's `State` struct.
- Use `@Shared` for state shared across multiple features.
- Use `@Bindable` in views for two-way bindings to store state.
- Derive values with computed properties; avoid storing derived state.
- Use `@ObservationIgnored` for non-observable stored properties.

## Architecture (TCA)
- Use `@Reducer` macro for all feature reducers.
- Define `State` as a struct, `Action` as an enum.
- Use `@Dependency` for injectable dependencies (networking, persistence).
- Scope stores for child features with `.scope()`.
- Keep reducer `body` pure; all side effects go through `Effect`.
- One feature = one Reducer file with State, Action, and body.

## Effects & Dependencies (TCA)
- Use `Effect.run` for async side effects (API calls, persistence).
- Register dependencies with `@DependencyClient` macro.
- Provide live and test implementations via `DependencyValues` extension.
- Use `Effect.cancel(id:)` for cancellable long-running effects.
- Chain effects with `.concatenate` (sequential) or `.merge` (parallel).
- Use `@Dependency(\.dismiss)` for programmatic view dismissal.

## Navigation (TCA)
- Use TCA's navigation tools: `@Presents`, `PresentationAction`.
- Define navigation destination state in parent reducer with `@Presents`.
- Use `navigationDestination(store:)` or `sheet(store:)` in views.
- Handle deep links by dispatching actions to set navigation state.
- Use `StackState` and `StackAction` for NavigationStack paths.

## Data Persistence (iOS 17+)
- Use SwiftData for object graph persistence in new projects.
- Define `@Model` classes with explicit schema attributes.
- Use `@Query` for reactive data fetching directly in views.
- Wrap SwiftData access in a `@DependencyClient` for testability.
- Consider Core Data only for complex migration requirements.

## Networking
- Use `async/await` with `URLSession` for all network calls.
- Define typed request/response models conforming to `Codable`.
- Handle errors with `Result` or typed throws; never ignore errors.
- Set explicit timeouts on all network requests.
- Wrap network layer in `@DependencyClient` for testing.

## Concurrency
- Use structured concurrency: `async/await`, `TaskGroup`, `AsyncStream`.
- Mark UI-bound types and methods with `@MainActor`.
- Use `actor` for shared mutable state requiring synchronization.
- Ensure types passed across concurrency boundaries are `Sendable`.
- Use `Task.detached` sparingly; prefer structured tasks.

## Testing (TCA)
- Use `TestStore` for exhaustive reducer testing.
- Assert state changes with `store.send(.action)` and verify mutations.
- Use `store.receive(.action)` to assert effects that send actions.
- Override dependencies with `withDependencies { $0.apiClient = .mock }`.
- Use `TestClock` from swift-clocks for time-based effect testing.
- Exhaustive testing: verify all state changes and received actions.

## Error Handling
- Define domain-specific error enums conforming to `Error`.
- Propagate errors with typed throws (Swift 6) where possible.
- Map errors to user-friendly messages for display.
- Log errors with context (request ID, user action) for debugging.
- Use `AlertState` in TCA for presenting errors to users.

## Accessibility
- Add `.accessibilityLabel()` to all interactive elements.
- Support Dynamic Type with `.font(.body)` and scalable layouts.
- Test all flows with VoiceOver enabled.
- Use semantic views (`Button`, `Toggle`, `Picker`) over raw gestures.
- Provide `.accessibilityHint()` for complex interactions.

## Performance
- Profile with Instruments (Time Profiler, Allocations, SwiftUI).
- Minimize view body recomputation; use `@Previewable` for previews.
- Use `AsyncImage` for lazy image loading with placeholders.
- Avoid large arrays in State; paginate or virtualize long lists.
- Use `Equatable` conformance for State to optimize diffing.

## Build & Deploy
- Use Xcode build configurations for environment-specific settings.
- Add SwiftLint as a build phase for consistent code style.
- Use fastlane for CI/CD automation (build, test, deploy).
- Test on real devices before release; simulator misses edge cases.
- Use TestFlight for beta distribution; gather crash reports.
</CODE_GUIDE_STACK_SWIFT_SWIFTUI>
