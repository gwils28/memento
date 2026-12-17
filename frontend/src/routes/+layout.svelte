<script lang="ts">
	import '@fontsource/archivo/800.css';
	import '@fontsource/archivo/900.css';
	import '@fontsource/ibm-plex-sans/400.css';
	import '@fontsource/ibm-plex-sans/500.css';
	import '@fontsource/ibm-plex-sans/600.css';
	import '@fontsource/ibm-plex-mono/400.css';
	import '@fontsource/ibm-plex-mono/500.css';
	import '../app.css';

	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '#lib/api.ts';
	import favicon from '#lib/assets/favicon.svg';
	import { i18n, setLocale, t, type Key } from '#lib/i18n/index.svelte.ts';
	import { theme, toggleTheme } from '#lib/theme.svelte.ts';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

	const links: { href: string; label: Key }[] = [
		{ href: '/', label: 'nav.grid' },
		{ href: '/journal', label: 'nav.journal' },
		{ href: '/goals', label: 'nav.goals' },
		{ href: '/timeline', label: 'nav.timeline' },
		{ href: '/stats', label: 'nav.stats' },
		{ href: '/poster', label: 'nav.poster' },
		{ href: '/settings', label: 'nav.settings' }
	];

	async function logout() {
		await api.logout();
		await goto('/login', { invalidateAll: true });
	}
</script>

<svelte:head>
	<title>Memento</title>
	<link rel="icon" href={favicon} />
</svelte:head>

<header class="site-header">
	<a class="brand" href="/">Memento</a>
	{#if data.authenticated && data.profile}
		<nav aria-label="Navigation">
			{#each links as link (link.href)}
				<a href={link.href} aria-current={page.url.pathname === link.href ? 'page' : undefined}>
					{t(link.label)}
				</a>
			{/each}
		</nav>
	{/if}
	<div class="tools">
		<button
			class="tool mono"
			onclick={() => setLocale(i18n.locale === 'fr' ? 'en' : 'fr')}
			title={t('nav.language')}
			aria-label={t('nav.language')}
		>
			{i18n.locale === 'fr' ? 'EN' : 'FR'}
		</button>
		<button class="tool" onclick={toggleTheme} title={t('nav.theme')} aria-label={t('nav.theme')}>
			{theme.dark ? '☀' : '☾'}
		</button>
		{#if data.authenticated}
			<button class="tool" onclick={logout}>{t('nav.logout')}</button>
		{/if}
	</div>
</header>

<main>
	{@render children()}
</main>

<style>
	.site-header {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1.5rem;
		padding: 0.75rem clamp(1rem, 4vw, 2.5rem);
		border-bottom: 1px solid var(--border);
	}
	.brand {
		font-family: var(--font-display);
		font-weight: 900;
		font-size: 1.35rem;
		letter-spacing: -0.035em;
		color: var(--accent);
		text-decoration: none;
	}
	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1.1rem;
	}
	nav a {
		color: var(--text);
		text-decoration: none;
		font-weight: 500;
		padding: 0.2rem 0;
		border-bottom: 2px solid transparent;
	}
	nav a:hover,
	nav a[aria-current='page'] {
		border-bottom-color: var(--accent);
	}
	.tools {
		margin-left: auto;
		display: flex;
		gap: 0.4rem;
	}
	.tool {
		background: transparent;
		border: 1px solid var(--border);
		border-radius: 0.375rem;
		padding: 0.2rem 0.6rem;
		font-size: 0.85rem;
		cursor: pointer;
	}
	.tool:hover {
		border-color: var(--accent);
	}
	main {
		max-width: 76rem;
		margin: 0 auto;
		padding: 2rem clamp(1rem, 4vw, 2.5rem) 4rem;
	}
	@media print {
		.site-header {
			display: none;
		}
		main {
			padding: 0;
			max-width: none;
		}
	}
</style>
