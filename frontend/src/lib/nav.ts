export const NAV = [
	{ label: 'Главная', href: '/dashboard', icon: 'home' },
	{ label: 'Тесты', href: '/tests', icon: 'clipboard' },
	{ label: 'Назначения', href: '/assignments', icon: 'send' },
	{ label: 'Классы', href: '/classes', icon: 'grid' },
	{ label: 'Ученики', href: '/students', icon: 'users' },
	{ label: 'Аналитика', href: '/analytics', icon: 'chart' },
	{ label: 'Настройки', href: '/settings', icon: 'gear' }
];

export const ICONS: Record<string, string> = {
	home: 'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10',
	clipboard: 'M9 4h6v2H9zM7 6h10v14H7zM10 11h4M10 15h4',
	send: 'M4 12l16-8-6 16-3-6z',
	grid: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
	users: 'M8 11a3 3 0 100-6 3 3 0 000 6zM2 20a6 6 0 0112 0M17 11a3 3 0 100-6M16 20a6 6 0 016-0',
	chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
	gear: 'M12 8a4 4 0 100 8 4 4 0 000-8zM3 12h2M19 12h2M12 3v2M12 19v2M6 6l1 1M17 17l1 1M6 18l1-1M17 7l1-1'
};
