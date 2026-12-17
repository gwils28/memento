<script lang="ts">
	import { api } from '#lib/api.ts';
	import WeekGrid from '#lib/components/WeekGrid.svelte';
	import WeekPanel from '#lib/components/WeekPanel.svelte';
	import { percentLived, weekInfo } from '#lib/grid.ts';
	import { formatDate, formatNumber, ordinal, t } from '#lib/i18n/index.svelte.ts';
	import type { Grid } from '#lib/types.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	let grid = $state<Grid | null>(null);
	let error = $state('');
	let selected = $state<number | null>(null);

	const current = $derived(grid ? weekInfo(grid.current_index, grid) : null);

	async function load() {
		try {
			grid = await api.grid();
			selected = grid.current_index;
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

	<div class="layout">
		<div class="grid-wrap">
			<WeekGrid {grid} bind:selected />
		</div>
		<WeekPanel {grid} index={selected} />
	</div>
{/if}

<style>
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
