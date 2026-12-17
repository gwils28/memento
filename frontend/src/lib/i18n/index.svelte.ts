import { parseDate } from '../dates';
import { en } from './en';
import { fr } from './fr';

export type Locale = 'fr' | 'en';
export type Key = keyof typeof fr;

const STORAGE_KEY = 'memento.lang';
const dictionaries: Record<Locale, Record<Key, string>> = { fr, en };
const intlLocales: Record<Locale, string> = { fr: 'fr-FR', en: 'en-GB' };

function initialLocale(): Locale {
	try {
		return localStorage.getItem(STORAGE_KEY) === 'en' ? 'en' : 'fr';
	} catch {
		return 'fr';
	}
}

export const i18n = $state({ locale: initialLocale() });

export function setLocale(locale: Locale): void {
	i18n.locale = locale;
	document.documentElement.lang = locale;
	try {
		localStorage.setItem(STORAGE_KEY, locale);
	} catch {
		// private browsing: the choice lasts for the session only
	}
}

/** Translate `key`, replacing {name} placeholders with `params`. */
export function t(key: Key, params: Record<string, string | number> = {}): string {
	return dictionaries[i18n.locale][key].replace(/\{(\w+)\}/g, (match, name) =>
		name in params ? String(params[name]) : match
	);
}

export function formatNumber(value: number, options?: Intl.NumberFormatOptions): string {
	return new Intl.NumberFormat(intlLocales[i18n.locale], options).format(value);
}

export function formatDate(iso: string, month: 'long' | 'short' = 'long'): string {
	return new Intl.DateTimeFormat(intlLocales[i18n.locale], {
		day: 'numeric',
		month,
		year: 'numeric',
		timeZone: 'UTC'
	}).format(parseDate(iso));
}

/** "37ᵉ" in French, "37th" in English. */
export function ordinal(value: number): string {
	if (i18n.locale === 'fr') return value === 1 ? '1ʳᵉ' : `${value}ᵉ`;
	const rule = new Intl.PluralRules('en', { type: 'ordinal' }).select(value);
	return `${value}${{ one: 'st', two: 'nd', few: 'rd' }[rule as string] ?? 'th'}`;
}
