export function now(): number {
  return performance.now();
}

export function elapsed(start: number): number {
  return performance.now() - start;
}
