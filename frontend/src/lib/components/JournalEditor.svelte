<script lang="ts">
	import { api } from '#lib/api.ts';
	import { t } from '#lib/i18n/index.svelte.ts';

	interface Props {
		/** Global index of the week being written. */
		index: number;
		hasEntry: boolean;
		/** Called after an entry is saved or deleted. */
		onchange: () => void;
	}

	let { index, hasEntry, onchange }: Props = $props();

	let note = $state('');
	let mood = $state<number | null>(null);
	let status = $state<'idle' | 'saved' | 'error'>('idle');
	let detail = $state('');
	// The week whose content is in the form; a change of week reloads it.
	let loaded = $state<number | null>(null);

	$effect(() => {
		const week = index;
		if (week === loaded) return;
		note = '';
		mood = null;
		status = 'idle';
		loaded = week;
		if (!hasEntry) return;
		api.journalEntry(week).then((entry) => {
			if (entry && loaded === week) {
				note = entry.note;
				mood = entry.mood;
			}
		});
	});

	const empty = $derived(note.trim() === '' && mood === null);

	async function save(event: SubmitEvent) {
		event.preventDefault();
		try {
			await api.saveJournal(index, { note, mood });
			status = 'saved';
			onchange();
		} catch (cause) {
			status = 'error';
			detail = cause instanceof Error ? cause.message : String(cause);
		}
	}

	async function remove() {
		await api.deleteJournal(index);
		note = '';
		mood = null;
		status = 'idle';
		onchange();
	}
</script>

<form class="journal" onsubmit={save}>
	<label class="field">
		<span>{t('journal.note')}</span>
		<textarea
			bind:value={note}
			rows="5"
			maxlength="10000"
			placeholder={t('journal.placeholder')}
			oninput={() => (status = 'idle')}
		></textarea>
	</label>
	<div class="mood" role="radiogroup" aria-label={t('journal.mood')}>
		<span class="label">{t('journal.mood')}</span>
		{#each [1, 2, 3, 4, 5] as value (value)}
			<button
				type="button"
				role="radio"
				aria-checked={mood === value}
				aria-label={t('journal.mood.value', { n: value })}
				class:on={mood !== null && value <= mood}
				onclick={() => {
					mood = mood === value ? null : value;
					status = 'idle';
				}}
			></button>
		{/each}
	</div>
	<div class="actions">
		<button class="button small" disabled={empty}>{t('common.save')}</button>
		{#if hasEntry}
			<button type="button" class="button danger small" onclick={remove}>
				{t('common.delete')}
			</button>
		{/if}
		{#if status === 'saved'}<span class="mono saved" role="status">{t('common.saved')}</span>{/if}
	</div>
	{#if status === 'error'}
		<p class="alert error" role="alert">{t('common.error', { detail })}</p>
	{/if}
</form>

<style>
	.journal {
		margin-top: 1rem;
	}
	textarea {
		resize: vertical;
		line-height: 1.5;
	}
	.mood {
		display: flex;
		align-items: center;
		gap: 0.35rem;
		margin-bottom: 1rem;
	}
	.mood .label {
		margin-right: 0.4rem;
	}
	.mood button {
		width: 1.15rem;
		height: 1.15rem;
		padding: 0;
		border-radius: 22%;
		border: 1px solid var(--amber-fill);
		background: transparent;
		cursor: pointer;
	}
	.mood button.on {
		background: var(--amber-fill);
	}
	.actions {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}
	.saved {
		font-size: 0.8rem;
		color: var(--muted);
	}
</style>
