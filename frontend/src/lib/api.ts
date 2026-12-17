import type {
	Counter,
	CounterInput,
	Goal,
	GoalInput,
	Grid,
	JournalEntry,
	JournalInput,
	Milestone,
	MilestoneInput,
	Period,
	PeriodInput,
	Profile,
	ProfileInput,
	Quote,
	Sex,
	Stats,
	Suggestion
} from './types';

export class ApiError extends Error {
	constructor(
		public status: number,
		public detail: string
	) {
		super(detail);
	}
}

type Fetch = typeof fetch;

async function request<T>(method: string, path: string, body?: unknown, f: Fetch = fetch): Promise<T> {
	const response = await f(`/api${path}`, {
		method,
		headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
		body: body === undefined ? undefined : JSON.stringify(body),
		credentials: 'same-origin'
	});
	if (response.status === 401 && !path.startsWith('/auth/')) {
		// The session expired: back to the login page.
		location.assign('/login');
	}
	if (!response.ok) {
		let detail = response.statusText;
		try {
			const payload = await response.json();
			detail = typeof payload.detail === 'string' ? payload.detail : JSON.stringify(payload.detail);
		} catch {
			// keep the status text
		}
		throw new ApiError(response.status, detail);
	}
	return response.status === 204 ? (undefined as T) : ((await response.json()) as T);
}

/** Resolve to null instead of throwing when the resource does not exist. */
async function orNull<T>(promise: Promise<T>): Promise<T | null> {
	try {
		return await promise;
	} catch (error) {
		if (error instanceof ApiError && error.status === 404) return null;
		throw error;
	}
}

export const api = {
	me: (f?: Fetch) => request<{ authenticated: boolean }>('GET', '/auth/me', undefined, f),
	login: (password: string) => request<{ authenticated: boolean }>('POST', '/auth/login', { password }),
	logout: () => request<{ authenticated: boolean }>('POST', '/auth/logout'),
	profile: (f?: Fetch) => orNull(request<Profile>('GET', '/profile', undefined, f)),
	saveProfile: (body: ProfileInput) => request<Profile>('PUT', '/profile', body),
	suggestion: (birthDate: string, sex: Sex | null) =>
		request<Suggestion>(
			'GET',
			`/deadline/suggestion?birth_date=${birthDate}${sex ? `&sex=${sex}` : ''}`
		),
	grid: () => request<Grid>('GET', '/grid'),
	stats: () => request<Stats>('GET', '/stats'),
	createCounter: (body: CounterInput) => request<Counter>('POST', '/counters', body),
	updateCounter: (id: number, body: CounterInput) =>
		request<Counter>('PUT', `/counters/${id}`, body),
	deleteCounter: (id: number) => request<void>('DELETE', `/counters/${id}`),
	periods: () => request<Period[]>('GET', '/periods'),
	savePeriod: (body: PeriodInput, id: number | null) =>
		id === null
			? request<Period>('POST', '/periods', body)
			: request<Period>('PUT', `/periods/${id}`, body),
	deletePeriod: (id: number) => request<void>('DELETE', `/periods/${id}`),
	milestones: () => request<Milestone[]>('GET', '/milestones'),
	saveMilestone: (body: MilestoneInput, id: number | null) =>
		id === null
			? request<Milestone>('POST', '/milestones', body)
			: request<Milestone>('PUT', `/milestones/${id}`, body),
	deleteMilestone: (id: number) => request<void>('DELETE', `/milestones/${id}`),
	journal: () => request<JournalEntry[]>('GET', '/journal'),
	journalEntry: (index: number) => orNull(request<JournalEntry>('GET', `/journal/${index}`)),
	saveJournal: (index: number, body: JournalInput) =>
		request<JournalEntry>('PUT', `/journal/${index}`, body),
	deleteJournal: (index: number) => request<void>('DELETE', `/journal/${index}`),
	goals: () => request<Goal[]>('GET', '/goals'),
	saveGoal: (body: GoalInput, id: number | null) =>
		id === null ? request<Goal>('POST', '/goals', body) : request<Goal>('PUT', `/goals/${id}`, body),
	deleteGoal: (id: number) => request<void>('DELETE', `/goals/${id}`),
	quote: (lang: string) => request<Quote>('GET', `/quote?lang=${lang}`),
	posterUrl: (format: string, lang: string, download = false) =>
		`/api/poster.svg?format=${format}&lang=${lang}${download ? '&download=true' : ''}`,
	poster: async (format: string, lang: string) => {
		const response = await fetch(api.posterUrl(format, lang), { credentials: 'same-origin' });
		if (!response.ok) throw new ApiError(response.status, response.statusText);
		return response.text();
	}
};
