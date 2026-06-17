/**
 * CounterDisplay — presentational component that renders the current
 * counter value in a clear, readable format.
 *
 * It is a pure, controlled component: it derives everything from its
 * props and holds no state of its own.  Because React re-renders on prop
 * changes, the displayed value updates in real time as the parent's
 * counter state changes, and the `aria-live` region announces each new
 * value to assistive technology.
 *
 * LAYER: interfaces (web) — presentation only, no business logic.
 */

import type { CounterDisplayProps } from "@/types/counter";

export function CounterDisplay({
  value,
  min = null,
  max = null,
  label = "Counter value",
  className = "",
}: CounterDisplayProps) {
  const atMax = max !== null && value >= max;
  const atMin = min !== null && value <= min;

  // Boundary state drives both styling and the accessible description.
  const boundary: "max" | "min" | null = atMax ? "max" : atMin ? "min" : null;

  const valueColor = atMax
    ? "text-amber-600 dark:text-amber-400"
    : atMin
      ? "text-rose-600 dark:text-rose-400"
      : "text-gray-900 dark:text-gray-50";

  const ringColor = atMax
    ? "ring-amber-400 dark:ring-amber-500"
    : atMin
      ? "ring-rose-400 dark:ring-rose-500"
      : "ring-gray-200 dark:ring-gray-800";

  return (
    <section
      aria-label={label}
      className={`w-full max-w-xs mx-auto rounded-2xl bg-white dark:bg-gray-950 p-6 sm:p-8 text-center ring-1 ${ringColor} transition-colors ${className}`}
    >
      <h2 className="text-xs sm:text-sm font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
        {label}
      </h2>

      {/*
        role="status" + aria-live="polite": screen readers announce the new
        value whenever it changes, without interrupting the user.
      */}
      <p
        role="status"
        aria-live="polite"
        aria-atomic="true"
        className={`mt-2 font-bold tabular-nums leading-none tracking-tight text-6xl sm:text-7xl ${valueColor} transition-colors`}
      >
        {value}
        {/* Screen-reader-only boundary context, read as part of the announcement. */}
        {boundary && (
          <span className="sr-only">
            {boundary === "max" ? ", at maximum" : ", at minimum"}
          </span>
        )}
      </p>

      {/* Boundary indicator — visually distinguishes min/max states. */}
      {boundary && (
        <p
          className={`mt-4 inline-block rounded-full px-3 py-0.5 text-xs font-medium ${
            boundary === "max"
              ? "bg-amber-100 text-amber-700 dark:bg-amber-900 dark:text-amber-300"
              : "bg-rose-100 text-rose-700 dark:bg-rose-900 dark:text-rose-300"
          }`}
        >
          {boundary === "max" ? "Maximum reached" : "Minimum reached"}
        </p>
      )}

      {/* Range hint, when bounds are configured. */}
      {(min !== null || max !== null) && (
        <p className="mt-3 text-xs text-gray-400 dark:text-gray-500">
          Range: {min !== null ? min : "−∞"} to {max !== null ? max : "∞"}
        </p>
      )}
    </section>
  );
}

export default CounterDisplay;
