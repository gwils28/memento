<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cellState, weekInfo } from '#lib/grid.ts';
	import { formatDate, t } from '#lib/i18n/index.svelte.ts';
	import type { Grid } from '#lib/types.ts';

	interface Props {
		grid: Grid;
		index: number | null;
		children?: Snippet;
	}

	let { grid, index, children }: Props = $props();

	const info = $derived(index === null ? null : weekInfo(index, grid));
	const state = $derived(index === null ? null : cellState(index, grid));
</script>

<aside class="card panel" aria-live="polite">
	{#if info && state}
		<p class="label">{t(`week.state.${state}`)}</p>
		<h2>{t('week.title', { week: info.week, age: info.age })}</h2>
		<p class="mono range">
			{t('week.range', { start: formatDate(info.start), end: formatDate(info.end) })}
		</p>
		{@render children?.()}
	{:else}
		<p class="muted">{t('week.pick')}</p>
	{/if}
</aside>

<style>
	.panel {
		position: sticky;
		top: 1rem;
	}
	.range {
		font-size: 0.85rem;
		color: var(--muted);
	}
	h2 {
		margin-top: 0.25rem;
	}
</style>
