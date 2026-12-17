<script lang="ts">
	import { api } from '#lib/api.ts';
	import { formatDate, formatNumber, t } from '#lib/i18n/index.svelte.ts';
	import type { Counter, Stats } from '#lib/types.ts';

	let stats = $state<Stats | null>(null);
	let error = $state('');

	// Counter form: `editing` is the id being modified, or null for a new one.
	let editing = $state<number | null>(null);
	let label = $state('');
	let perYear = $state<number | null>(null);
	let endDate = $state('');

	async function load() {
		try {
			stats = await api.stats();
		} catch (cause) {
			error = t('common.error', { detail: String(cause) });
		}
	}
	load();

	function reset() {
		editing = null;
		label = '';
		perYear = null;
		endDate = '';
	}

	function edit(counter: Counter) {
		editing = counter.id;
		label = counter.label;
		perYear = counter.per_year;
		endDate = counter.end_date ?? '';
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		if (perYear === null) return;
		const body = { label: label.trim(), per_year: perYear, end_date: endDate || null };
		error = '';
		try {
			if (editing === null) await api.createCounter(body);
			else await api.updateCounter(editing, body);
			reset();
			await load();
		} catch (cause) {
			error = t('common.error', { detail: String(cause) });
		}
	}

	async function remove(counter: Counter) {
		error = '';
		try {
			await api.deleteCounter(counter.id);
			if (editing === counter.id) reset();
		} catch (cause) {
			error = t('common.error', { detail: String(cause) });
		}
		await load();
	}
</script>

<h1>{t('stats.title')}</h1>
<p class="lead">{t('stats.lead')}</p>
{#if error}<p class="alert error" role="alert">{error}</p>{/if}

{#if stats}
	<h2>{t('stats.lived')}</h2>
	<div class="stats">
		<div class="stat">
			<div class="value green">{formatNumber(stats.days_lived)}</div>
			<div class="caption">{t('stats.days')}</div>
		</div>
		<div class="stat">
			<div class="value green">{formatNumber(stats.weeks_lived)}</div>
			<div class="caption">{t('stats.weeks')}</div>
		</div>
		<div class="stat">
			<div class="value green">
				{formatNumber(stats.percent_elapsed, { maximumFractionDigits: 1 })} %
			</div>
			<div class="caption">{t('stats.percent')}</div>
		</div>
	</div>
	<div
		class="progress"
		role="progressbar"
		aria-valuemin="0"
		aria-valuemax="100"
		aria-valuenow={Math.round(stats.percent_elapsed)}
		aria-label={t('stats.percent')}
	>
		<div style:width="{stats.percent_elapsed}%"></div>
	</div>

	<h2>{t('stats.remaining')}</h2>
	<div class="stats">
		<div class="stat">
			<div class="value">{formatNumber(stats.days_remaining)}</div>
			<div class="caption">{t('stats.days')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(stats.weeks_remaining)}</div>
			<div class="caption">{t('stats.weeks')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(stats.weekends_remaining)}</div>
			<div class="caption">{t('stats.weekends')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(stats.summers_remaining)}</div>
			<div class="caption">{t('stats.summers')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(stats.birthdays_remaining)}</div>
			<div class="caption">{t('stats.birthdays')}</div>
		</div>
	</div>
	<p class="note mono">{t('stats.summers.note')}</p>

	{#if stats.next_milestones.length > 0}
		<h2>{t('milestones.next')}</h2>
		<ul class="items">
			{#each stats.next_milestones as milestone (milestone.id)}
				<li class="card">
					<div class="count">
						<span class="value">{formatNumber(milestone.weeks_until)}</span>
						<span class="caption">{t('stats.weeks')}</span>
					</div>
					<div class="what">
						<h3>{milestone.label}</h3>
						<p class="mono">{formatDate(milestone.date)}</p>
					</div>
				</li>
			{/each}
		</ul>
	{/if}

	<h2>{t('counters.title')}</h2>
	<p class="muted">{t('counters.lead')}</p>
	{#if stats.counters.length === 0}
		<p class="alert">{t('counters.empty')}</p>
	{:else}
		<ul class="counters">
			{#each stats.counters as counter (counter.id)}
				<li class="card">
					<div class="count">
						<span class="value">{formatNumber(counter.remaining)}</span>
						<span class="caption">{t('counters.remaining')}</span>
					</div>
					<div class="what">
						<h3>{counter.label}</h3>
						<p class="mono">
							{t('counters.until', {
								rate: formatNumber(counter.per_year),
								date: formatDate(counter.until)
							})}
						</p>
					</div>
					<div class="actions">
						<button class="button ghost small" onclick={() => edit(counter)}>
							{t('common.edit')}
						</button>
						<button class="button danger small" onclick={() => remove(counter)}>
							{t('common.delete')}
						</button>
					</div>
				</li>
			{/each}
		</ul>
	{/if}

	<form class="card form" onsubmit={save}>
		<label class="field">
			<span>{t('counters.label')}</span>
			<input type="text" bind:value={label} maxlength="120" required />
		</label>
		<label class="field">
			<span>{t('counters.perYear')}</span>
			<input type="number" bind:value={perYear} min="0.01" step="0.01" required />
		</label>
		<label class="field">
			<span>{t('counters.endDate')}</span>
			<input type="date" bind:value={endDate} />
		</label>
		<div class="buttons">
			<button class="button">{t(editing === null ? 'common.add' : 'common.save')}</button>
			{#if editing !== null}
				<button type="button" class="button ghost" onclick={reset}>{t('common.cancel')}</button>
			{/if}
		</div>
	</form>
{:else if !error}
	<p class="muted">{t('common.loading')}</p>
{/if}

<style>
	h2 {
		margin-top: 2.25rem;
	}
	.progress {
		height: 0.5rem;
		margin-top: 0.75rem;
		border-radius: 999px;
		background: var(--cell-empty);
		overflow: hidden;
	}
	.progress div {
		height: 100%;
		background: var(--accent);
	}
	.note {
		font-size: 0.75rem;
		color: var(--muted);
		margin-top: 0.6rem;
	}
	.counters {
		list-style: none;
		padding: 0;
		display: grid;
		gap: 0.75rem;
	}
	.counters li {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem 1.5rem;
	}
	.count {
		min-width: 7rem;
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
	.what {
		flex: 1;
		min-width: 12rem;
	}
	.what h3,
	.what p {
		margin: 0;
	}
	.what p {
		font-size: 0.8rem;
		color: var(--muted);
	}
	.actions,
	.buttons {
		display: flex;
		gap: 0.5rem;
	}
	.form {
		margin-top: 1rem;
		display: grid;
		grid-template-columns: 2fr 1fr 1fr;
		gap: 0 1rem;
		align-items: end;
	}
	.form .buttons {
		grid-column: 1 / -1;
	}
	@media (max-width: 40rem) {
		.form {
			grid-template-columns: 1fr;
		}
	}
</style>
