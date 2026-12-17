import { addDays } from './dates';
import type { Grid } from './types';

export type CellState = 'lived' | 'current' | 'remaining' | 'bonus' | 'beyond';

/** State of the week with global index `index` (life year * 52 + week). */
export function cellState(index: number, grid: Grid): CellState {
	if (index === grid.current_index) return 'current';
	if (index < grid.current_index) return index > grid.deadline_index ? 'bonus' : 'lived';
	return index <= grid.deadline_index ? 'remaining' : 'beyond';
}

export interface WeekInfo {
	index: number;
	/** Completed years of life during this week: the row of the grid. */
	age: number;
	/** Week of the life year, 1 to 52. */
	week: number;
	start: string;
	/** Last day of the week, inclusive. */
	end: string;
}

/** Dates of a week, mirroring backend/src/memento/weeks.py: weeks last 7 days from the
 * birthday, and the 52nd one runs until the eve of the next birthday. */
export function weekInfo(index: number, grid: Grid): WeekInfo {
	const perYear = grid.weeks_per_year;
	const age = Math.floor(index / perYear);
	const week = index % perYear;
	const start = addDays(grid.year_starts[age], 7 * week);
	const nextStart = week === perYear - 1 ? grid.year_starts[age + 1] : addDays(start, 7);
	return { index, age, week: week + 1, start, end: addDays(nextStart, -1) };
}

export function percentLived(grid: Grid): number {
	const total = Math.max(grid.deadline_index, grid.current_index) + 1;
	return Math.min(100, (grid.lived_weeks / total) * 100);
}
