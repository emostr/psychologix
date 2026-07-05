import { api } from './api';
import { applyAccent, applyTheme, type Theme } from './theme';
import { setNotificationMode, type NotificationMode } from './toast';

export type Profile = { login: string; theme: Theme; accent: string; notifications: NotificationMode };
export type Status = {
	initialized: boolean;
	authenticated: boolean;
	unlocked: boolean;
	user: Profile | null;
};

export const auth = $state({
	loading: true,
	initialized: false,
	authenticated: false,
	unlocked: false,
	user: null as Profile | null
});

function apply(status: Status): void {
	auth.initialized = status.initialized;
	auth.authenticated = status.authenticated;
	auth.unlocked = status.unlocked;
	auth.user = status.user;
	if (status.user) {
		applyTheme(status.user.theme);
		applyAccent(status.user.accent);
		setNotificationMode(status.user.notifications);
	}
}

export async function refreshStatus(): Promise<void> {
	const status = await api.get<Status>('/auth/status/');
	apply(status);
	auth.loading = false;
}

export async function login(login: string, password: string, totp_code: string): Promise<void> {
	await api.post('/auth/login/', { login, password, totp_code });
	await refreshStatus();
}

export async function unlock(pin: string): Promise<void> {
	await api.post('/auth/unlock/', { pin });
	auth.unlocked = true;
}

export async function logout(): Promise<void> {
	await api.post('/auth/logout/', {});
	auth.authenticated = false;
	auth.unlocked = false;
	auth.user = null;
}

export function markUnlocked(): void {
	auth.unlocked = true;
}
