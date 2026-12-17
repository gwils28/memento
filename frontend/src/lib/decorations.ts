import type { Goal, Grid, Milestone, Period, PeriodColor } from './types';

/** What a cell of the grid shows on top of its lived / remaining state. */
export interface Decoration {
	/** CSS colour of the life period covering the week. */
	color?: string;
	milestone?: boolean;
	journal?: boolean;
	goal?: boolean;
}

export const PERIOD_COLORS: PeriodColor[] = [
	'moss',
	'leaf',
	'amber',
	'ochre',
	'brick',
	'clay',
	'stone'
];

export function periodColor(color: PeriodColor): string {
	return `var(--period-${color})`;
}

/** Decorations per week index. Where periods overlap, the one that started last wins. */
export function buildDecorations(grid: Grid): Map<number, Decoration> {
	const cells = new Map<number, Decoration>();
	const last = grid.rows * grid.weeks_per_year - 1;
	const at = (index: number): Decoration => {
		let cell = cells.get(index);
		if (!cell) cells.set(index, (cell = {}));
		return cell;
	};
	const byStart = [...grid.periods].sort((a, b) => a.start_index - b.start_index || a.id - b.id);
	for (const period of byStart) {
		for (let index = period.start_index; index <= Math.min(period.end_index, last); index++) {
			at(index).color = periodColor(period.color);
		}
	}
	for (const milestone of grid.milestones) {
		if (milestone.index <= last) at(milestone.index).milestone = true;
	}
	for (const entry of grid.journal) {
		if (entry.index <= last) at(entry.index).journal = true;
	}
	for (const goal of grid.goals) {
		// Only goals still to reach are drawn.
		if (goal.status === 'open' && goal.index <= last) at(goal.index).goal = true;
	}
	return cells;
}

export function periodsInWeek(grid: Grid, index: number): Period[] {
	return grid.periods.filter((period) => period.start_index <= index && index <= period.end_index);
}

export function milestonesInWeek(grid: Grid, index: number): Milestone[] {
	return grid.milestones.filter((milestone) => milestone.index === index);
}

export function goalsInWeek(grid: Grid, index: number): Goal[] {
	return grid.goals.filter((goal) => goal.index === index);
}
