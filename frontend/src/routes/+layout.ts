import { redirect } from '@sveltejs/kit';
import { api } from '#lib/api.ts';
import type { LayoutLoad } from './$types';

// Single-page application: everything renders in the browser.
export const ssr = false;
export const prerender = false;

export const load: LayoutLoad = async ({ url, fetch }) => {
	const { authenticated } = await api.me(fetch);
	const onLogin = url.pathname === '/login';
	if (!authenticated) {
		if (!onLogin) redirect(307, '/login');
		return { authenticated, profile: null };
	}
	if (onLogin) redirect(307, '/');
	const profile = await api.profile(fetch);
	// First run: nothing can be drawn before the birth date and deadline are set.
	if (!profile && url.pathname !== '/settings') redirect(307, '/settings');
	return { authenticated, profile };
};
