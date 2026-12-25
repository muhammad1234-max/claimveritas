import "server-only";

/** The explorer shows source files that are not for the public. It exists only in development. */
export function explorerEnabled() {
  return process.env.NODE_ENV !== "production" && process.env.CLAIMVERITAS_DEV_RETRIEVAL === "1";
}
