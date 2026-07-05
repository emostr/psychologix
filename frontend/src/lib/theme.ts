export type Theme = 'system' | 'light' | 'dark';

export const ACCENT_PRESETS = [
	{ name: 'Оранжевый', value: '#ff450a' },
	{ name: 'Янтарный', value: '#c77800' },
	{ name: 'Красный', value: '#d13438' },
	{ name: 'Маджента', value: '#b4009e' },
	{ name: 'Фиолетовый', value: '#8a4fbd' },
	{ name: 'Синий', value: '#0078d4' },
	{ name: 'Бирюзовый', value: '#008a82' },
	{ name: 'Зелёный', value: '#4a8f23' }
];

function darken(hex: string, amount = 0.22): string {
	const clean = hex.replace('#', '');
	const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
	const n = parseInt(full, 16);
	const r = Math.round(((n >> 16) & 255) * (1 - amount));
	const g = Math.round(((n >> 8) & 255) * (1 - amount));
	const b = Math.round((n & 255) * (1 - amount));
	return '#' + [r, g, b].map((x) => x.toString(16).padStart(2, '0')).join('');
}

export function applyTheme(theme: Theme): void {
	const root = document.documentElement;
	if (theme === 'system') root.removeAttribute('data-theme');
	else root.setAttribute('data-theme', theme);
	localStorage.setItem('theme', theme);
}

export function applyAccent(value: string): void {
	const root = document.documentElement;
	root.style.setProperty('--accent', value);
	root.style.setProperty('--accent-dim', darken(value));
	localStorage.setItem('accent', value);
}

export function initTheme(): void {
	applyTheme((localStorage.getItem('theme') as Theme) ?? 'system');
	applyAccent(localStorage.getItem('accent') ?? '#ff450a');
}
