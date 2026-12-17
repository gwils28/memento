export type Sex = 'F' | 'M';
export type DeadlineMode = 'insee' | 'age' | 'date';

export interface Profile {
	birth_date: string;
	sex: Sex | null;
	deadline_mode: DeadlineMode;
	deadline_date: string;
	deadline_age: number;
}

export interface ProfileInput {
	birth_date: string;
	sex: Sex | null;
	deadline_mode: DeadlineMode;
	deadline_age?: number | null;
	deadline_date?: string | null;
}

export interface Suggestion {
	deadline_date: string;
	deadline_age: number;
	remaining_years: number;
	table_year: number;
	averaged: boolean;
	source_title: string;
	source_url: string;
}

export interface Grid {
	today: string;
	birth_date: string;
	deadline_date: string;
	weeks_per_year: number;
	rows: number;
	current_index: number;
	deadline_index: number;
	lived_weeks: number;
	remaining_weeks: number;
	bonus_weeks: number;
	/** One date per row plus the end of the last row. */
	year_starts: string[];
}
