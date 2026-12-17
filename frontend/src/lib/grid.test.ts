import { describe, expect, it } from 'vitest';
import { cellState, percentLived, weekInfo } from './grid';
import type { Grid } from './types';

const grid: Grid = {
	today: '2026-12-17',
	birth_date: '1990-05-15',
	deadline_date: '1992-05-15',
	weeks_per_year: 52,
	rows: 3,
	current_index: 60,
	deadline_index: 104,
	lived_weeks: 60,
	remaining_weeks: 44,
	bonus_weeks: 0,
	year_starts: ['1990-05-15', '1991-05-15', '1992-05-15', '1993-05-15'],
	periods: [],
	milestones: [],
	journal: [],
	reminder: { current_week_done: false, streak: 0 },
	goals: []
};

describe('cellState', () => {
	it('splits the grid around the current week and the deadline', () => {
		expect(cellState(0, grid)).toBe('lived');
		expect(cellState(60, grid)).toBe('current');
		expect(cellState(61, grid)).toBe('remaining');
		expect(cellState(104, grid)).toBe('remaining');
		expect(cellState(105, grid)).toBe('beyond');
	});

	it('marks weeks lived past the deadline as bonus', () => {
		const late = { ...grid, current_index: 120, deadline_index: 104 };
		expect(cellState(104, late)).toBe('lived');
		expect(cellState(110, late)).toBe('bonus');
		expect(cellState(120, late)).toBe('current');
	});
});

describe('weekInfo', () => {
	it('gives seven-day weeks from the birthday', () => {
		expect(weekInfo(0, grid)).toEqual({
			index: 0,
			age: 0,
			week: 1,
			start: '1990-05-15',
			end: '1990-05-21'
		});
	});

	it('ends the 52nd week on the eve of the next birthday', () => {
		const last = weekInfo(51, grid);
		expect(last.start).toBe('1991-05-07');
		expect(last.end).toBe('1991-05-14');
		expect(weekInfo(52, grid).start).toBe('1991-05-15');
	});

	it('covers the last row thanks to the extra year start', () => {
		expect(weekInfo(155, grid).end).toBe('1993-05-14');
	});
});

describe('percentLived', () => {
	it('is the share of complete weeks before the current one', () => {
		expect(percentLived(grid)).toBeCloseTo((60 / 105) * 100);
	});
});
