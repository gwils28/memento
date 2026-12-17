<script lang="ts">
	import { api } from '#lib/api.ts';
	import { PERIOD_COLORS, periodColor } from '#lib/decorations.ts';
	import { formatDate, formatNumber, t } from '#lib/i18n/index.svelte.ts';
	import type { Milestone, Period, PeriodColor } from '#lib/types.ts';

	let periods = $state<Period[] | null>(null);
	let milestones = $state<Milestone[]>([]);
	let error = $state('');

	// Period form: `periodId` is the one being modified, or null for a new one.
	let periodId = $state<number | null>(null);
	let periodLabel = $state('');
	let periodColorKey = $state<PeriodColor>('leaf');
	let periodStart = $state('');
	let periodEnd = $state('');

	let milestoneId = $state<number | null>(null);
	let milestoneLabel = $state('');
	let milestoneDate = $state('');
	let milestoneNote = $state('');

	async function load() {
		try {
			[periods, milestones] = await Promise.all([api.periods(), api.milestones()]);
		} catch (cause) {
			fail(cause);
		}
	}
	load();

	function fail(cause: unknown) {
		error = t('common.error', { detail: cause instanceof Error ? cause.message : String(cause) });
	}

	function resetPeriod() {
		periodId = null;
		periodLabel = '';
		periodStart = '';
		periodEnd = '';
	}

	function editPeriod(period: Period) {
		periodId = period.id;
		periodLabel = period.label;
		periodColorKey = period.color;
		periodStart = period.start_date;
		periodEnd = period.end_date ?? '';
	}

	async function savePeriod(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		try {
			await api.savePeriod(
				{
					label: periodLabel,
					color: periodColorKey,
					start_date: periodStart,
					end_date: periodEnd || null
				},
				periodId
			);
			resetPeriod();
			await load();
		} catch (cause) {
			fail(cause);
		}
	}

	async function removePeriod(period: Period) {
		error = '';
		try {
			await api.deletePeriod(period.id);
			if (periodId === period.id) resetPeriod();
		} catch (cause) {
			fail(cause);
		}
		await load();
	}

	function resetMilestone() {
		milestoneId = null;
		milestoneLabel = '';
		milestoneDate = '';
		milestoneNote = '';
	}

	function editMilestone(milestone: Milestone) {
		milestoneId = milestone.id;
		milestoneLabel = milestone.label;
		milestoneDate = milestone.date;
		milestoneNote = milestone.note ?? '';
	}

	async function saveMilestone(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		try {
			await api.saveMilestone(
				{ label: milestoneLabel, date: milestoneDate, note: milestoneNote.trim() || null },
				milestoneId
			);
			resetMilestone();
			await load();
		} catch (cause) {
			fail(cause);
		}
	}

	async function removeMilestone(milestone: Milestone) {
		error = '';
		try {
			await api.deleteMilestone(milestone.id);
			if (milestoneId === milestone.id) resetMilestone();
		} catch (cause) {
			fail(cause);
		}
		await load();
	}

	function distance(milestone: Milestone): string {
		if (milestone.weeks_until === 0) return t('milestones.thisWeek');
		return milestone.weeks_until > 0
			? t('milestones.in', {
					weeks: formatNumber(milestone.weeks_until),
					days: formatNumber(milestone.days_until)
				})
			: t('milestones.ago', { weeks: formatNumber(-milestone.weeks_until) });
	}
</script>

<h1>{t('timeline.title')}</h1>
<p class="lead">{t('timeline.lead')}</p>
{#if error}<p class="alert error" role="alert">{error}</p>{/if}

{#if periods}
	<section>
		<h2>{t('periods.title')}</h2>
		{#if periods.length === 0}
			<p class="alert">{t('periods.empty')}</p>
		{:else}
			<ul class="items">
				{#each periods as period (period.id)}
					<li class="card">
						<span class="swatch" style:background={periodColor(period.color)}></span>
						<div class="what">
							<h3>{period.label}</h3>
							<p class="mono">
								{period.end_date
									? t('periods.range', {
											start: formatDate(period.start_date, 'short'),
											end: formatDate(period.end_date, 'short')
										})
									: t('periods.since', { start: formatDate(period.start_date, 'short') })}
								· {t('periods.weeks', {
									n: formatNumber(period.end_index - period.start_index + 1)
								})}
							</p>
						</div>
						{#if period.ongoing}<span class="badge">{t('periods.ongoing')}</span>{/if}
						<div class="row-actions">
							<button class="button ghost small" onclick={() => editPeriod(period)}>
								{t('common.edit')}
							</button>
							<button class="button danger small" onclick={() => removePeriod(period)}>
								{t('common.delete')}
							</button>
						</div>
					</li>
				{/each}
			</ul>
		{/if}

		<form class="card form" onsubmit={savePeriod}>
			<label class="field wide">
				<span>{t('periods.label')}</span>
				<input type="text" bind:value={periodLabel} maxlength="120" required />
			</label>
			<label class="field">
				<span>{t('periods.start')}</span>
				<input type="date" bind:value={periodStart} required />
			</label>
			<label class="field">
				<span>{t('periods.end')}</span>
				<input type="date" bind:value={periodEnd} min={periodStart} />
			</label>
			<fieldset class="colors">
				<legend>{t('periods.color')}</legend>
				{#each PERIOD_COLORS as color (color)}
					<label title={t(`color.${color}`)}>
						<input type="radio" name="color" value={color} bind:group={periodColorKey} />
						<span class="swatch" style:background={periodColor(color)}></span>
						<span class="name">{t(`color.${color}`)}</span>
					</label>
				{/each}
			</fieldset>
			<div class="row-actions">
				<button class="button">{t(periodId === null ? 'common.add' : 'common.save')}</button>
				{#if periodId !== null}
					<button type="button" class="button ghost" onclick={resetPeriod}>
						{t('common.cancel')}
					</button>
				{/if}
			</div>
		</form>
	</section>

	<section>
		<h2>{t('milestones.title')}</h2>
		{#if milestones.length === 0}
			<p class="alert">{t('milestones.empty')}</p>
		{:else}
			<ul class="items">
				{#each milestones as milestone (milestone.id)}
					<li class="card">
						<div class="what">
							<h3>{milestone.label}</h3>
							<p class="mono">{formatDate(milestone.date)} · {distance(milestone)}</p>
							{#if milestone.note}<p>{milestone.note}</p>{/if}
						</div>
						<div class="row-actions">
							<button class="button ghost small" onclick={() => editMilestone(milestone)}>
								{t('common.edit')}
							</button>
							<button class="button danger small" onclick={() => removeMilestone(milestone)}>
								{t('common.delete')}
							</button>
						</div>
					</li>
				{/each}
			</ul>
		{/if}

		<form class="card form" onsubmit={saveMilestone}>
			<label class="field wide">
				<span>{t('milestones.label')}</span>
				<input type="text" bind:value={milestoneLabel} maxlength="120" required />
			</label>
			<label class="field">
				<span>{t('milestones.date')}</span>
				<input type="date" bind:value={milestoneDate} required />
			</label>
			<label class="field wide">
				<span>{t('milestones.note')}</span>
				<input type="text" bind:value={milestoneNote} maxlength="2000" />
			</label>
			<div class="row-actions">
				<button class="button">{t(milestoneId === null ? 'common.add' : 'common.save')}</button>
				{#if milestoneId !== null}
					<button type="button" class="button ghost" onclick={resetMilestone}>
						{t('common.cancel')}
					</button>
				{/if}
			</div>
		</form>
	</section>
{:else if !error}
	<p class="muted">{t('common.loading')}</p>
{/if}

<style>
	section {
		margin-top: 2.25rem;
	}
	.form {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 0 1rem;
		align-items: end;
	}
	.form .wide {
		grid-column: span 2;
	}
	.form .colors,
	.form .row-actions {
		grid-column: 1 / -1;
	}
	.colors {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem 1.1rem;
	}
	.colors label {
		display: flex;
		align-items: center;
		gap: 0.35rem;
		cursor: pointer;
	}
	.colors .name {
		font-size: 0.85rem;
	}
	@media (max-width: 44rem) {
		.form {
			grid-template-columns: 1fr;
		}
		.form .wide {
			grid-column: auto;
		}
	}
</style>
