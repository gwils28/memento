import { describe, expect, it } from 'vitest';
import { buildDecorations, goalsInWeek, milestonesInWeek, periodsInWeek } from './decorations';
import type { Goal, Grid, Milestone, Period } from './types';

const period = (id: number, color: Period['color'], start: number, end: number): Period => ({
	id,
	label: `p${id}`,
	color,
	start_date: '2000-01-01',
	end_date: null,
	start_index: start,
	end_index: end,
	ongoing: false
});

const milestone = (id: number, index: number): Milestone => ({
	id,
	label: `m${id}`,
	date: '2000-01-01',
	note: null,
	index,
	weeks_until: 0,
	days_until: 0
});

const goal = (id: number, index: number, status: Goal['status']): Goal => ({
	id,
	title: `g${id}`,
	note: null,
	target_date: '2000-01-01',
	status,
	index,
	weeks_left: 0,
	days_left: 0,
	closed_on: null,
	overdue: false
});

const grid: Grid = {
	today: '2026-12-17',
	birth_date: '1990-05-15',
	deadline_date: '1992-05-15',
	weeks_per_year: 52,
	rows: 2,
	current_index: 60,
	deadline_index: 103,
	lived_weeks: 60,
	remaining_weeks: 43,
	bonus_weeks: 0,
	year_starts: ['1990-05-15', '1991-05-15', '1992-05-15'],
	periods: [period(2, 'amber', 10, 12), period(1, 'leaf', 5, 20), period(3, 'brick', 100, 400)],
	milestones: [milestone(1, 11), milestone(2, 30), milestone(3, 999)],
	journal: [
		{ index: 30, mood: 4 },
		{ index: 59, mood: null }
	],
	reminder: { current_week_done: false, streak: 1 },
	goals: [goal(1, 70, 'open'), goal(2, 71, 'done'), goal(3, 72, 'dropped')]
};

describe('buildDecorations', () => {
	const cells = buildDecorations(grid);

	it('colours every week of a period', () => {
		expect(cells.get(5)?.color).toBe('var(--period-leaf)');
		expect(cells.get(20)?.color).toBe('var(--period-leaf)');
		expect(cells.get(21)).toBeUndefined();
	});

	it('lets the period that started last win an overlap', () => {
		expect(cells.get(11)?.color).toBe('var(--period-amber)');
		expect(cells.get(13)?.color).toBe('var(--period-leaf)');
	});

	it('stops at the last cell of the grid', () => {
		expect(cells.get(103)?.color).toBe('var(--period-brick)');
		expect(cells.has(104)).toBe(false);
		expect(cells.has(999)).toBe(false);
	});

	it('marks milestones, also inside a period', () => {
		expect(cells.get(11)).toEqual({ color: 'var(--period-amber)', milestone: true });
		expect(cells.get(30)).toEqual({ milestone: true, journal: true });
	});

	it('marks open goals only', () => {
		expect(cells.get(70)).toEqual({ goal: true });
		expect(cells.has(71)).toBe(false);
		expect(cells.has(72)).toBe(false);
		expect(goalsInWeek(grid, 71).map((g) => g.id)).toEqual([2]);
	});

	it('marks written weeks', () => {
		expect(cells.get(59)).toEqual({ journal: true });
		expect(cells.get(58)).toBeUndefined();
	});
});

describe('items in a week', () => {
	it('lists the periods and milestones of a week', () => {
		expect(periodsInWeek(grid, 11).map((p) => p.id)).toEqual([2, 1]);
		expect(periodsInWeek(grid, 50)).toEqual([]);
		expect(milestonesInWeek(grid, 30).map((m) => m.id)).toEqual([2]);
	});
});
