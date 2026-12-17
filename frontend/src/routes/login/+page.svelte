<script lang="ts">
	import { goto } from '$app/navigation';
	import { ApiError, api } from '#lib/api.ts';
	import { t } from '#lib/i18n/index.svelte.ts';

	let password = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		busy = true;
		error = '';
		try {
			await api.login(password);
			await goto('/', { invalidateAll: true });
		} catch (cause) {
			const status = cause instanceof ApiError ? cause.status : 0;
			error =
				status === 401
					? t('login.wrong')
					: status === 429
						? t('login.throttled')
						: t('common.error', { detail: String(cause) });
		} finally {
			busy = false;
		}
	}
</script>

<section class="login">
	<h1>{t('login.title')}</h1>
	<p class="lead">{t('login.lead')}</p>
	<form class="card" onsubmit={submit}>
		<label class="field">
			<span>{t('login.password')}</span>
			<!-- svelte-ignore a11y_autofocus -->
			<input type="password" bind:value={password} autocomplete="current-password" required autofocus />
		</label>
		{#if error}<p class="alert error" role="alert">{error}</p>{/if}
		<button class="button" disabled={busy}>{t('login.submit')}</button>
	</form>
</section>

<style>
	.login {
		max-width: 24rem;
		margin: 12vh auto 0;
	}
	h1 {
		color: var(--accent);
	}
</style>
