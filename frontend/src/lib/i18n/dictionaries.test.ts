import { describe, expect, it } from 'vitest';
import { en } from './en';
import { fr } from './fr';

const EM_DASH = String.fromCharCode(0x2014);
const placeholders = (text: string) => [...text.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();

describe('dictionaries', () => {
	it('have the same keys in French and English', () => {
		expect(Object.keys(en).sort()).toEqual(Object.keys(fr).sort());
	});

	it('use the same placeholders in both languages', () => {
		for (const key of Object.keys(fr) as (keyof typeof fr)[]) {
			expect(placeholders(en[key]), key).toEqual(placeholders(fr[key]));
		}
	});

	it('have no empty text and no em dash', () => {
		for (const text of [...Object.values(fr), ...Object.values(en)]) {
			expect(text.trim()).not.toBe('');
			expect(text).not.toContain(EM_DASH);
		}
	});
});
