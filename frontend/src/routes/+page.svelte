<script lang="ts">
	import { api } from '#lib/api.ts';
	import { page } from '$app/state';
	import JournalEditor from '#lib/components/JournalEditor.svelte';
	import WeekGrid from '#lib/components/WeekGrid.svelte';
	import WeekPanel from '#lib/components/WeekPanel.svelte';
	import {
		buildDecorations,
		goalsInWeek,
		milestonesInWeek,
		periodColor,
		periodsInWeek
	} from '#lib/decorations.ts';
	import { percentLived, weekInfo } from '#lib/grid.ts';
	import { formatDate, formatNumber, ordinal, t } from '#lib/i18n/index.svelte.ts';
	import { i18n } from '#lib/i18n/index.svelte.ts';
	import type { Grid, Quote } from '#lib/types.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	let grid = $state<Grid | null>(null);
	let error = $state('');
	let selected = $state<number | null>(null);

	let quote = $state<Quote | null>(null);
	// The quote follows the interface language.
	$effect(() => {
		const lang = i18n.locale;
		api
			.quote(lang)
			.then((result) => {
				if (lang === i18n.locale) quote = result;
			})
			.catch(() => (quote = null));
	});

	const current = $derived(grid ? weekInfo(grid.current_index, grid) : null);
	const decorations = $derived(grid ? buildDecorations(grid) : new Map());
	const weekPeriods = $derived(grid && selected !== null ? periodsInWeek(grid, selected) : []);
	const weekGoals = $derived(grid && selected !== null ? goalsInWeek(grid, selected) : []);
	const weekMilestones = $derived(
		grid && selected !== null ? milestonesInWeek(grid, selected) : []
	);

	const selectedHasEntry = $derived(
		grid !== null && selected !== null && grid.journal.some((entry) => entry.index === selected)
	);

	async function load() {
		try {
			grid = await api.grid();
			if (selected === null) {
				// A link from the journal page can point at a week: /?week=1234
				const asked = Number(page.url.searchParams.get('week') ?? NaN);
				const last = grid.rows * grid.weeks_per_year - 1;
				selected = Number.isInteger(asked) && asked >= 0 && asked <= last ? asked : grid.current_index;
			}
		} catch (cause) {
			error = t('common.error', { detail: String(cause) });
		}
	}
	load();
</script>

{#if error}
	<p class="alert error" role="alert">{error}</p>
{:else if !grid || !current}
	<p class="muted">{t('common.loading')}</p>
{:else}
	<p class="label">{formatDate(grid.today)}</p>
	<h1>{t('home.title', { week: current.week, year: ordinal(current.age + 1) })}</h1>
	<p class="lead">{t('home.lead')}</p>

	<div class="stats">
		<div class="stat">
			<div class="value green">{formatNumber(grid.lived_weeks)}</div>
			<div class="caption">{t('home.lived')}</div>
		</div>
		<div class="stat">
			<div class="value">{formatNumber(grid.remaining_weeks)}</div>
			<div class="caption">{t('home.remaining')}</div>
		</div>
		{#if grid.bonus_weeks > 0}
			<div class="stat">
				<div class="value">{formatNumber(grid.bonus_weeks)}</div>
				<div class="caption">{t('home.bonus')}</div>
			</div>
		{/if}
		<div class="stat">
			<div class="value green">
				{formatNumber(percentLived(grid), { maximumFractionDigits: 1 })} %
			</div>
			<div class="caption">{t('home.percent')}</div>
		</div>
	</div>

	<p class="deadline mono">
		{t('home.deadline', {
			date: formatDate(grid.deadline_date),
			age: formatNumber(data.profile?.deadline_age ?? 0, { maximumFractionDigits: 1 })
		})}
	</p>
	{#if grid.current_index > grid.deadline_index}
		<p class="alert amber">{t('home.pastDeadline')}</p>
	{/if}

	{#if !grid.reminder.current_week_done}
		<p class="alert amber reminder">
			{t('reminder.todo')}
			<button class="button small" onclick={() => (selected = grid?.current_index ?? null)}>
				{t('reminder.write')}
			</button>
		</p>
	{/if}
	{#if grid.reminder.streak > 1}
		<p><span class="badge">{t('reminder.streak', { n: grid.reminder.streak })}</span></p>
	{/if}

	<div class="layout">
		<div class="grid-wrap">
			<WeekGrid {grid} {decorations} bind:selected />
		</div>
		<WeekPanel {grid} index={selected}>
			{#if selected !== null}
				{#if selected <= grid.current_index}
					<JournalEditor index={selected} hasEntry={selectedHasEntry} onchange={load} />
				{:else}
					<p class="muted future">{t('journal.future')}</p>
				{/if}
			{/if}
			{#if weekMilestones.length > 0}
				<ul class="week-items">
					{#each weekMilestones as milestone (milestone.id)}
						<li>
							<span class="dot"></span>
							<span>
								<strong>{milestone.label}</strong>
								<span class="mono when">{formatDate(milestone.date, 'short')}</span>
								{#if milestone.note}<br />{milestone.note}{/if}
							</span>
						</li>
					{/each}
				</ul>
			{/if}
			{#if weekGoals.length > 0}
				<ul class="week-items">
					{#each weekGoals as goal (goal.id)}
						<li>
							<span class="diamond"></span>
							<span>
								<a href="/goals">{goal.title}</a>
								{#if goal.status !== 'open'}
									<span class="mono when">{t(`goals.status.${goal.status}`)}</span>
								{/if}
							</span>
						</li>
					{/each}
				</ul>
			{/if}
			{#if weekPeriods.length > 0}
				<ul class="week-items">
					{#each weekPeriods as period (period.id)}
						<li>
							<span class="swatch" style:background={periodColor(period.color)}></span>
							{period.label}
						</li>
					{/each}
				</ul>
			{/if}
		</WeekPanel>
	</div>
	{#if quote}
		<figure class="quote">
			<blockquote>{quote.text}</blockquote>
			<figcaption>
				<strong>{quote.author}</strong>
				<span class="mono">
					{t('quote.source', {
						work: quote.work,
						ref: quote.ref,
						translator: quote.translator,
						year: quote.year
					})}
					<a href={quote.url} target="_blank" rel="noreferrer">{t('quote.link')}</a>
				</span>
			</figcaption>
		</figure>
	{/if}
{/if}

<style>
	.quote {
		margin: 3rem 0 0;
		padding-left: 1.25rem;
		border-left: 4px solid var(--amber-fill);
		max-width: 46rem;
	}
	.quote blockquote {
		margin: 0 0 0.6rem;
		font-size: 1.2rem;
		line-height: 1.5;
	}
	.quote figcaption {
		display: grid;
		gap: 0.15rem;
	}
	.quote .mono {
		font-size: 0.75rem;
		color: var(--muted);
	}
	.reminder {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1rem;
	}
	.future {
		font-size: 0.9rem;
		margin: 0.75rem 0 0;
	}
	.week-items {
		list-style: none;
		padding: 0;
		margin: 0.75rem 0 0;
		display: grid;
		gap: 0.4rem;
	}
	.week-items li {
		display: flex;
		align-items: baseline;
		gap: 0.5rem;
	}
	.week-items .swatch {
		align-self: center;
	}
	.week-items .dot {
		width: 0.6rem;
		height: 0.6rem;
		border-radius: 50%;
		background: var(--text);
		flex: none;
	}
	.week-items .diamond {
		width: 0.55rem;
		height: 0.55rem;
		transform: rotate(45deg);
		box-shadow: inset 0 0 0 2px var(--amber-fill);
		flex: none;
		align-self: center;
	}
	.week-items .when {
		font-size: 0.75rem;
		color: var(--muted);
		margin-left: 0.25rem;
	}
	.deadline {
		font-size: 0.85rem;
		color: var(--muted);
		margin: 1rem 0 1.5rem;
	}
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 19rem;
		gap: 2rem;
		align-items: start;
	}
	@media (max-width: 60rem) {
		.layout {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
