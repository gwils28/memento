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
	let busy = $state(false);
	// True once the user has typed or picked a mood: a late answer from the server must
	// not replace it.
	let dirty = $state(false);
	// The week whose content is in the form; a change of week reloads it.
	let loaded = $state<number | null>(null);

	$effect(() => {
		const week = index;
		if (week === loaded) return;
		note = '';
		mood = null;
		status = 'idle';
		dirty = false;
		loaded = week;
		if (!hasEntry) return;
		api
			.journalEntry(week)
			.then((entry) => {
				if (entry && loaded === week && !dirty) {
					note = entry.note;
					mood = entry.mood;
				}
			})
			.catch((cause) => {
				if (loaded === week) fail(cause);
			});
	});

	const empty = $derived(note.trim() === '' && mood === null);

	function fail(cause: unknown) {
		status = 'error';
		detail = cause instanceof Error ? cause.message : String(cause);
	}

	function touch() {
		dirty = true;
		status = 'idle';
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		const week = index;
		busy = true;
		try {
			await api.saveJournal(week, { note, mood });
			// The selection may have moved on while the request was in flight.
			if (week === index) {
				status = 'saved';
				dirty = false;
			}
			onchange();
		} catch (cause) {
			if (week === index) fail(cause);
		} finally {
			busy = false;
		}
	}

	async function remove() {
		const week = index;
		busy = true;
		try {
			await api.deleteJournal(week);
			if (week === index) {
				note = '';
				mood = null;
				status = 'idle';
				dirty = false;
			}
			onchange();
		} catch (cause) {
			if (week === index) fail(cause);
		} finally {
			busy = false;
		}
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
			oninput={touch}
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
					touch();
				}}
			></button>
		{/each}
	</div>
	<div class="actions">
		<button class="button small" disabled={empty || busy}>{t('common.save')}</button>
		{#if hasEntry}
			<button type="button" class="button danger small" onclick={remove} disabled={busy}>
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
