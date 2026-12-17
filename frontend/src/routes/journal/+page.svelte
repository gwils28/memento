<script lang="ts">
	import { api } from '#lib/api.ts';
	import { formatDate, formatNumber, t } from '#lib/i18n/index.svelte.ts';
	import type { JournalEntry } from '#lib/types.ts';

	const WEEKS_PER_YEAR = 52;

	let entries = $state<JournalEntry[] | null>(null);
	let error = $state('');

	api
		.journal()
		.then((result) => (entries = result))
		.catch((cause) => (error = t('common.error', { detail: String(cause) })));
</script>

<h1>{t('journal.title')}</h1>
<p class="lead">{t('journal.lead')}</p>
{#if error}<p class="alert error" role="alert">{error}</p>{/if}

{#if entries}
	{#if entries.length === 0}
		<p class="alert">{t('journal.empty')}</p>
	{:else}
		<p class="label">{t(entries.length === 1 ? 'journal.count.one' : 'journal.count', {
				n: formatNumber(entries.length)
			})}</p>
		<ol class="entries">
			{#each entries as entry (entry.week_index)}
				<li class="card">
					<header>
						<div>
							<h2>
								{t('journal.week', {
									week: (entry.week_index % WEEKS_PER_YEAR) + 1,
									age: Math.floor(entry.week_index / WEEKS_PER_YEAR)
								})}
							</h2>
							<p class="mono dates">
								{t('week.range', {
									start: formatDate(entry.start, 'short'),
									end: formatDate(entry.end, 'short')
								})}
							</p>
						</div>
						{#if entry.mood !== null}
							<div
								class="mood"
								role="img"
								aria-label={t('journal.mood.value', { n: entry.mood })}
							>
								{#each [1, 2, 3, 4, 5] as value (value)}
									<span class:on={value <= entry.mood}></span>
								{/each}
							</div>
						{/if}
					</header>
					{#if entry.note}<p class="note">{entry.note}</p>{/if}
					<a class="open mono" href="/?week={entry.week_index}">{t('journal.open')}</a>
				</li>
			{/each}
		</ol>
	{/if}
{:else if !error}
	<p class="muted">{t('common.loading')}</p>
{/if}

<style>
	.entries {
		list-style: none;
		padding: 0;
		display: grid;
		gap: 0.75rem;
		max-width: 46rem;
	}
	header {
		display: flex;
		justify-content: space-between;
		align-items: start;
		gap: 1rem;
	}
	h2 {
		font-size: 1.15rem;
		margin: 0;
	}
	.dates {
		font-size: 0.8rem;
		color: var(--muted);
		margin: 0.15rem 0 0;
	}
	.note {
		white-space: pre-wrap;
		margin: 0.75rem 0 0;
	}
	.mood {
		display: flex;
		gap: 0.25rem;
		padding-top: 0.3rem;
	}
	.mood span {
		width: 0.7rem;
		height: 0.7rem;
		border-radius: 22%;
		box-shadow: inset 0 0 0 1px var(--amber-fill);
	}
	.mood span.on {
		background: var(--amber-fill);
	}
	.open {
		display: inline-block;
		margin-top: 0.75rem;
		font-size: 0.8rem;
	}
</style>
