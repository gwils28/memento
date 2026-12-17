<script lang="ts">
	import { untrack } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, api } from '#lib/api.ts';
	import { formatDate, formatNumber, t } from '#lib/i18n/index.svelte.ts';
	import type { DeadlineMode, Sex, Suggestion } from '#lib/types.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	// The form starts from the saved profile and is then edited freely.
	const initial = untrack(() => data.profile);
	let birthDate = $state(initial?.birth_date ?? '');
	let sex = $state<Sex | ''>(initial?.sex ?? '');
	let mode = $state<DeadlineMode>(initial?.deadline_mode ?? 'insee');
	let age = $state<number | null>(initial ? Math.round(initial.deadline_age * 10) / 10 : 85);
	let deadlineDate = $state(initial?.deadline_date ?? '');

	let suggestion = $state<Suggestion | null>(null);
	let error = $state('');
	let saved = $state(false);
	let busy = $state(false);

	// Refresh the Insee suggestion whenever the birth date or sex changes.
	$effect(() => {
		const birth = birthDate;
		const chosenSex = sex || null;
		if (!birth) {
			suggestion = null;
			return;
		}
		let stale = false;
		api
			.suggestion(birth, chosenSex)
			.then((result) => {
				if (!stale) suggestion = result;
			})
			.catch(() => {
				if (!stale) suggestion = null;
			});
		return () => {
			stale = true;
		};
	});

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		busy = true;
		error = '';
		saved = false;
		try {
			await api.saveProfile({
				birth_date: birthDate,
				sex: sex || null,
				deadline_mode: mode,
				deadline_age: mode === 'age' ? age : null,
				deadline_date: mode === 'date' ? deadlineDate : null
			});
			if (initial) {
				saved = true;
			} else {
				await goto('/', { invalidateAll: true });
			}
		} catch (cause) {
			error =
				cause instanceof ApiError && cause.status === 409
					? t(
							cause.detail.includes('journal')
								? 'settings.error.birthLocked'
								: 'settings.error.birthBeforeEntries'
						)
					: t('common.error', { detail: cause instanceof Error ? cause.message : String(cause) });
		} finally {
			busy = false;
		}
	}
</script>

<h1>{t('settings.title')}</h1>
{#if !initial}
	<p class="lead">{t('settings.welcome')}</p>
{/if}

<form class="card form" onsubmit={submit}>
	<label class="field">
		<span>{t('settings.birth')}</span>
		<input type="date" bind:value={birthDate} required />
	</label>

	<label class="field">
		<span>{t('settings.sex')}</span>
		<select bind:value={sex}>
			<option value="">{t('settings.sex.none')}</option>
			<option value="F">{t('settings.sex.F')}</option>
			<option value="M">{t('settings.sex.M')}</option>
		</select>
	</label>

	<fieldset>
		<legend>{t('settings.deadline')}</legend>
		{#each ['insee', 'age', 'date'] as const as option (option)}
			<label class="choice">
				<input type="radio" name="mode" value={option} bind:group={mode} />
				{t(`settings.mode.${option}`)}
			</label>
		{/each}

		{#if mode === 'insee'}
			{#if suggestion}
				<div class="alert suggestion">
					<p>
						{t('settings.suggestion', {
							years: formatNumber(suggestion.remaining_years, { maximumFractionDigits: 1 }),
							date: formatDate(suggestion.deadline_date),
							age: formatNumber(suggestion.deadline_age, { maximumFractionDigits: 1 })
						})}
					</p>
					{#if suggestion.averaged}<p>{t('settings.suggestion.averaged')}</p>{/if}
					<p class="small">
						{t('settings.suggestion.caveat', { year: suggestion.table_year })}
						<a href={suggestion.source_url} target="_blank" rel="noreferrer">
							{t('settings.suggestion.source', { title: suggestion.source_title })}
						</a>
					</p>
				</div>
			{/if}
		{:else if mode === 'age'}
			<label class="field">
				<span>{t('settings.age')}</span>
				<input type="number" bind:value={age} min="1" max="130" step="0.1" required />
			</label>
		{:else}
			<label class="field">
				<span>{t('settings.date')}</span>
				<input type="date" bind:value={deadlineDate} required />
			</label>
		{/if}
	</fieldset>

	{#if error}<p class="alert error" role="alert">{error}</p>{/if}
	{#if saved}<p class="alert" role="status">{t('common.saved')}</p>{/if}
	<button class="button" disabled={busy}>{t('common.save')}</button>
</form>

<style>
	.form {
		max-width: 36rem;
	}
	.choice {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		margin: 0.25rem 0;
	}
	.suggestion {
		margin-top: 0.75rem;
	}
	.suggestion p:last-child {
		margin-bottom: 0;
	}
	.small {
		font-size: 0.85rem;
		color: var(--muted);
	}
	fieldset .field {
		margin: 0.75rem 0 0;
	}
</style>
