const STORAGE_KEY = 'memento.theme';

export const theme = $state({
	dark: typeof document !== 'undefined' && document.documentElement.dataset.theme === 'dark'
});

export function toggleTheme(): void {
	theme.dark = !theme.dark;
	document.documentElement.dataset.theme = theme.dark ? 'dark' : 'light';
	try {
		localStorage.setItem(STORAGE_KEY, theme.dark ? 'dark' : 'light');
	} catch {
		// private browsing: the choice lasts for the session only
	}
}
