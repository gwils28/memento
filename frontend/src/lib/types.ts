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
	periods: Period[];
	milestones: Milestone[];
	journal: { index: number; mood: number | null }[];
	reminder: { current_week_done: boolean; streak: number };
	goals: Goal[];
}

export interface CounterInput {
	label: string;
	per_year: number;
	end_date: string | null;
}

export interface Counter extends CounterInput {
	id: number;
	remaining: number;
	until: string;
}

export interface Stats {
	today: string;
	days_lived: number;
	days_remaining: number;
	weeks_lived: number;
	weeks_remaining: number;
	percent_elapsed: number;
	birthdays_remaining: number;
	summers_remaining: number;
	weekends_remaining: number;
	past_deadline: boolean;
	counters: Counter[];
	next_milestones: Milestone[];
}

export type PeriodColor = 'moss' | 'leaf' | 'amber' | 'ochre' | 'brick' | 'clay' | 'stone';

export interface PeriodInput {
	label: string;
	color: PeriodColor;
	start_date: string;
	/** Inclusive last day; null while ongoing. */
	end_date: string | null;
}

export interface Period extends PeriodInput {
	id: number;
	start_index: number;
	end_index: number;
	ongoing: boolean;
}

export interface MilestoneInput {
	label: string;
	date: string;
	note: string | null;
}

export interface Milestone extends MilestoneInput {
	id: number;
	index: number;
	weeks_until: number;
	days_until: number;
}

export interface JournalInput {
	note: string;
	mood: number | null;
}

export interface JournalEntry extends JournalInput {
	week_index: number;
	start: string;
	/** Last day of the week, inclusive. */
	end: string;
	updated_at: string;
}

export type GoalStatus = 'open' | 'done' | 'dropped';

export interface GoalInput {
	title: string;
	note: string | null;
	target_date: string;
	status: GoalStatus;
}

export interface Goal extends GoalInput {
	id: number;
	index: number;
	weeks_left: number;
	days_left: number;
	closed_on: string | null;
	overdue: boolean;
}

export interface Quote {
	text: string;
	author: string;
	work: string;
	ref: string;
	translator: string;
	year: number;
	url: string;
}
