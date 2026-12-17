/** Calendar dates travel as ISO strings (YYYY-MM-DD) and are handled in UTC, so the
 * browser time zone never shifts a day. */

const DAY_MS = 86_400_000;

export function parseDate(iso: string): Date {
	return new Date(`${iso}T00:00:00Z`);
}

export function toIso(date: Date): string {
	return date.toISOString().slice(0, 10);
}

export function addDays(iso: string, days: number): string {
	return toIso(new Date(parseDate(iso).getTime() + days * DAY_MS));
}

export function daysBetween(from: string, to: string): number {
	return Math.round((parseDate(to).getTime() - parseDate(from).getTime()) / DAY_MS);
}
