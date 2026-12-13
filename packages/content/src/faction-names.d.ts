/** Display-name substitution preserves the ledger ID and all other fields. */
export function currentFaction<T extends { id: string; name: string }>(
  faction: T
): Readonly<Omit<T, "name"> & { name: string }>;
export function currentFactionProse(text: string): string;
