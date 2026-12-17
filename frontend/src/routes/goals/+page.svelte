<script lang="ts">
	import { api } from '#lib/api.ts';
	import { formatDate, formatNumber, t } from '#lib/i18n/index.svelte.ts';
	import type { Goal, GoalStatus } from '#lib/types.ts';

	let goals = $state<Goal[] | null>(null);
	let error = $state('');

	// Form: `editing` is the goal being modified, or null for a new one.
	let editing = $state<Goal | null>(null);
	let title = $state('');
	let targetDate = $state('');
	let note = $state('');

	const open = $derived((goals ?? []).filter((goal) => goal.status === 'open'));
	const closed = $derived(
		(goals ?? [])
			.filter((goal) => goal.status !== 'open')
			.sort((a, b) => (b.closed_on ?? '').localeCompare(a.closed_on ?? ''))
	);
	const done = $derived(closed.filter((goal) => goal.status === 'done').length);
	const dropped = $derived(closed.length - done);

	async function load() {
		try {
			goals = await api.goals();
		} catch (cause) {
			fail(cause);
		}
	}
	load();

	function fail(cause: unknown) {
		error = t('common.error', { detail: cause instanceof Error ? cause.message : String(cause) });
	}

	function reset() {
		editing = null;
		title = '';
		targetDate = '';
		note = '';
	}

	function edit(goal: Goal) {
		editing = goal;
		title = goal.title;
		targetDate = goal.target_date;
		note = goal.note ?? '';
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		try {
			await api.saveGoal(
				{
					title,
					target_date: targetDate,
					note: note.trim() || null,
					status: editing?.status ?? 'open'
				},
				editing?.id ?? null
			);
			reset();
			await load();
		} catch (cause) {
			fail(cause);
		}
	}

	async function setStatus(goal: Goal, status: GoalStatus) {
		error = '';
		try {
			await api.saveGoal(
				{ title: goal.title, target_date: goal.target_date, note: goal.note, status },
				goal.id
			);
			await load();
		} catch (cause) {
			fail(cause);
		}
	}

	async function remove(goal: Goal) {
		error = '';
		try {
			await api.deleteGoal(goal.id);
			if (editing?.id === goal.id) reset();
		} catch (cause) {
			fail(cause);
		}
		await load();
	}

	function late(goal: Goal): string {
		return goal.weeks_left < 0
			? t('goals.overdue', { n: formatNumber(-goal.weeks_left) })
			: t('goals.overdue.days', { n: formatNumber(-goal.days_left) });
	}
</script>

<h1>{t('goals.title')}</h1>
<p class="lead">{t('goals.lead')}</p>
{#if error}<p class="alert error" role="alert">{error}</p>{/if}

{#if goals}
	<div class="stats">
		<div class="stat">
			<div class="value">{formatNumber(open.length)}</div>
			<div class="caption">{t('goals.stat.open')}</div>
		</div>
		<div class="stat">
			<div class="value green">{formatNumber(done)}</div>
			<div class="caption">{t('goals.stat.done')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(dropped)}</div>
			<div class="caption">{t('goals.stat.dropped')}</div>
		</div>
		{#if closed.length > 0}
			<div class="stat">
				<div class="value green">
					{formatNumber((done / closed.length) * 100, { maximumFractionDigits: 0 })} %
				</div>
				<div class="caption">{t('goals.stat.rate')}</div>
			</div>
		{/if}
	</div>

	<section>
		<h2>{t('goals.open')}</h2>
		{#if open.length === 0}
			<p class="alert">{t('goals.empty')}</p>
		{:else}
			<ul class="items">
				{#each open as goal (goal.id)}
					<li class="card">
						<div class="count" class:late={goal.overdue}>
							{#if goal.overdue}
								<span class="badge">{late(goal)}</span>
							{:else if goal.weeks_left === 0}
								<span class="badge">{t('goals.thisWeek')}</span>
							{:else}
								<span class="value">{formatNumber(goal.weeks_left)}</span>
								<span class="caption">{t('goals.weeksLeft')}</span>
							{/if}
						</div>
						<div class="what">
							<h3>{goal.title}</h3>
							<p class="mono">{t('goals.target', { date: formatDate(goal.target_date) })}</p>
							{#if goal.note}<p>{goal.note}</p>{/if}
						</div>
						<div class="row-actions">
							<button class="button small" onclick={() => setStatus(goal, 'done')}>
								{t('goals.markDone')}
							</button>
							<button class="button ghost small" onclick={() => setStatus(goal, 'dropped')}>
								{t('goals.markDropped')}
							</button>
							<button class="button ghost small" onclick={() => edit(goal)}>
								{t('common.edit')}
							</button>
							<button class="button danger small" onclick={() => remove(goal)}>
								{t('common.delete')}
							</button>
						</div>
					</li>
				{/each}
			</ul>
		{/if}

		<form class="card form" onsubmit={save}>
			<label class="field wide">
				<span>{t('goals.field.title')}</span>
				<input type="text" bind:value={title} maxlength="120" required />
			</label>
			<label class="field">
				<span>{t('goals.field.date')}</span>
				<input type="date" bind:value={targetDate} required />
			</label>
			<label class="field full">
				<span>{t('goals.field.note')}</span>
				<input type="text" bind:value={note} maxlength="2000" />
			</label>
			<div class="row-actions full">
				<button class="button">{t(editing === null ? 'common.add' : 'common.save')}</button>
				{#if editing !== null}
					<button type="button" class="button ghost" onclick={reset}>{t('common.cancel')}</button>
				{/if}
			</div>
		</form>
	</section>

	{#if closed.length > 0}
		<section>
			<h2>{t('goals.closed')}</h2>
			<ul class="items">
				{#each closed as goal (goal.id)}
					<li class="card">
						<span class="badge" class:kept={goal.status === 'done'}>
							{t(`goals.status.${goal.status}`)}
						</span>
						<div class="what">
							<h3>{goal.title}</h3>
							<p class="mono">
								{t('goals.target', { date: formatDate(goal.target_date, 'short') })}
								{#if goal.closed_on}
									· {t('goals.closedOn', { date: formatDate(goal.closed_on, 'short') })}
								{/if}
							</p>
						</div>
						<div class="row-actions">
							<button class="button ghost small" onclick={() => setStatus(goal, 'open')}>
								{t('goals.reopen')}
							</button>
							<button class="button danger small" onclick={() => remove(goal)}>
								{t('common.delete')}
							</button>
						</div>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
{:else if !error}
	<p class="muted">{t('common.loading')}</p>
{/if}

<style>
	section {
		margin-top: 2.25rem;
	}
	.count {
		min-width: 6.5rem;
	}
	.count .value {
		display: block;
		font-family: var(--font-display);
		font-weight: 900;
		font-size: 2.25rem;
		line-height: 1;
		letter-spacing: -0.04em;
		color: var(--amber);
	}
	.count .caption {
		font-family: var(--font-mono);
		font-size: 0.7rem;
		text-transform: uppercase;
		letter-spacing: 0.08em;
		color: var(--muted);
	}
	.count.late .badge {
		background: rgb(var(--brick-300) / 0.25);
		color: var(--danger);
	}
	.badge.kept {
		background: var(--accent-soft);
		color: var(--accent);
	}
	.form {
		display: grid;
		grid-template-columns: 2fr 1fr;
		gap: 0 1rem;
		align-items: end;
	}
	.form .full {
		grid-column: 1 / -1;
	}
	@media (max-width: 40rem) {
		.form {
			grid-template-columns: 1fr;
		}
	}
</style>
