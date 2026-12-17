<script lang="ts">
	import type { Decoration } from '#lib/decorations.ts';
	import { cellState } from '#lib/grid.ts';
	import { t } from '#lib/i18n/index.svelte.ts';
	import type { Grid } from '#lib/types.ts';

	interface Props {
		grid: Grid;
		selected?: number | null;
		decorations?: Map<number, Decoration>;
	}

	let { grid, selected = $bindable(null), decorations = new Map() }: Props = $props();

	const perYear = $derived(grid.weeks_per_year);
	const total = $derived(grid.rows * perYear);
	const rows = $derived(Array.from({ length: grid.rows }, (_, row) => row));
	const columns = $derived(Array.from({ length: perYear }, (_, column) => column));
	// One cell stays in the tab order; arrow keys move from there.
	const focusable = $derived(selected ?? grid.current_index);

	let container: HTMLDivElement;

	function indexOf(target: EventTarget | null): number | null {
		const value = (target as HTMLElement | null)?.dataset?.index;
		return value === undefined ? null : Number(value);
	}

	function pick(event: MouseEvent) {
		const index = indexOf(event.target);
		if (index !== null) selected = index;
	}

	function move(event: KeyboardEvent) {
		const from = indexOf(event.target);
		if (from === null) return;
		const steps: Record<string, number> = {
			ArrowLeft: -1,
			ArrowRight: 1,
			ArrowUp: -perYear,
			ArrowDown: perYear
		};
		const step = steps[event.key];
		if (step === undefined) return;
		event.preventDefault();
		const next = from + step;
		if (next < 0 || next >= total) return;
		selected = next;
		container.querySelector<HTMLElement>(`[data-index="${next}"]`)?.focus();
	}
</script>

<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<div
	class="weeks"
	role="group"
	aria-label={t('grid.label')}
	style:--columns={perYear}
	bind:this={container}
	onclick={pick}
	onkeydown={move}
>
	{#each rows as row (row)}
		<div class="age mono" aria-hidden="true">{row % 5 === 0 ? row : ''}</div>
		{#each columns as column (column)}
			{@const index = row * perYear + column}
			{@const decoration = decorations.get(index)}
			<button
				type="button"
				class="cell {cellState(index, grid)}"
				class:selected={index === selected}
				class:colored={decoration?.color}
				class:milestone={decoration?.milestone}
				class:journal={decoration?.journal}
				class:goal={decoration?.goal}
				style:--period={decoration?.color}
				data-index={index}
				tabindex={index === focusable ? 0 : -1}
				aria-label={t('grid.cell', { age: row, week: column + 1 })}
			></button>
		{/each}
	{/each}
</div>

<ul class="legend mono">
	<li><span class="cell lived"></span>{t('grid.legend.lived')}</li>
	<li><span class="cell current"></span>{t('grid.legend.current')}</li>
	<li><span class="cell remaining"></span>{t('grid.legend.remaining')}</li>
	{#if grid.bonus_weeks > 0}
		<li><span class="cell bonus"></span>{t('grid.legend.bonus')}</li>
	{/if}
	{#if grid.journal.length > 0}
		<li><span class="cell lived journal"></span>{t('grid.legend.journal')}</li>
	{/if}
	{#if grid.goals.some((goal) => goal.status === 'open')}
		<li><span class="cell remaining goal"></span>{t('grid.legend.goal')}</li>
	{/if}
	{#if grid.milestones.length > 0}
		<li><span class="cell lived milestone"></span>{t('grid.legend.milestone')}</li>
	{/if}
</ul>

<style>
	.weeks {
		display: grid;
		grid-template-columns: 1.6rem repeat(var(--columns), minmax(0, 1fr));
		gap: clamp(1px, 0.22vw, 3px);
		align-items: center;
	}
	.age {
		font-size: 0.62rem;
		color: var(--muted);
		text-align: right;
		padding-right: 0.3rem;
		line-height: 1;
	}
	.cell {
		display: block;
		aspect-ratio: 1;
		width: 100%;
		min-width: 0;
		padding: 0;
		border: 0;
		border-radius: 22%;
		background: var(--cell-empty);
		cursor: pointer;
		position: relative;
	}
	.cell.lived {
		background: var(--accent);
	}
	.cell.current {
		background: var(--amber-fill);
		box-shadow: 0 0 0 2px var(--bg), 0 0 0 3.5px var(--amber-fill);
		z-index: 1;
	}
	.cell.remaining {
		background: transparent;
		box-shadow: inset 0 0 0 1px var(--cell-empty);
	}
	.cell.bonus {
		background: var(--amber-soft);
		box-shadow: inset 0 0 0 1px var(--amber-fill);
	}
	.cell.beyond {
		visibility: hidden;
	}
	/* Life periods: full colour once lived, a tint while still ahead. */
	.cell.colored.lived,
	.cell.colored.bonus {
		background: var(--period);
		box-shadow: none;
	}
	.cell.colored.remaining {
		background: color-mix(in srgb, var(--period) 28%, transparent);
		box-shadow: inset 0 0 0 1px var(--period);
	}
	.cell.journal::after {
		content: '';
		position: absolute;
		inset: 32%;
		border-radius: 50%;
		background: var(--bg);
	}
	.cell.milestone {
		border-radius: 50%;
		box-shadow: 0 0 0 1.5px var(--bg), 0 0 0 2.5px var(--text);
		z-index: 1;
	}
	.cell.goal {
		box-shadow: inset 0 0 0 2px var(--amber-fill);
		transform: rotate(45deg) scale(0.85);
	}
	.cell.selected,
	.cell:hover {
		outline: 2px solid var(--text);
		outline-offset: 1px;
		z-index: 2;
	}
	.legend {
		list-style: none;
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem 1.2rem;
		padding: 0;
		margin: 1rem 0 0 1.6rem;
		font-size: 0.75rem;
		color: var(--muted);
	}
	.legend li {
		display: flex;
		align-items: center;
		gap: 0.4rem;
	}
	.legend .cell {
		width: 0.7rem;
		cursor: default;
		outline: none;
	}
</style>
