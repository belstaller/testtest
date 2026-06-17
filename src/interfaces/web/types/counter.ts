/**
 * Frontend type definitions for the Counter feature.
 *
 * These mirror the Counter value object in the domain layer
 * (src/domain/value_objects/counter.py).  They are interface-layer
 * types — they should never be used in domain or application logic.
 */

export interface CounterState {
  value: number;
  step: number;
  /** Inclusive lower bound, or null when unbounded. */
  min: number | null;
  /** Inclusive upper bound, or null when unbounded. */
  max: number | null;
}

export interface CounterDisplayProps {
  /** The current counter value to render. */
  value: number;
  /** Optional inclusive lower bound. Omit (or null) when unbounded. */
  min?: number | null;
  /** Optional inclusive upper bound. Omit (or null) when unbounded. */
  max?: number | null;
  /**
   * Accessible label describing what is being counted.
   * Defaults to "Counter value".
   */
  label?: string;
  /** Optional extra class names for the outer container. */
  className?: string;
}
