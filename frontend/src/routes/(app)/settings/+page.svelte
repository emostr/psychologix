<script lang="ts">
	import { api, ApiError } from '$lib/api';
	import { auth } from '$lib/auth.svelte';
	import { applyAccent, applyTheme, ACCENT_PRESETS, type Theme } from '$lib/theme';
	import { toast, setNotificationMode, type NotificationMode } from '$lib/toast';

	let theme = $state<Theme>(auth.user?.theme ?? 'system');
	let accent = $state(auth.user?.accent ?? '#ff450a');
	let notifications = $state<NotificationMode>(auth.user?.notifications ?? 'popup');
	let loginName = $state(auth.user?.login ?? '');

	let pwd = $state({ current_password: '', new_password: '', new_password_confirm: '' });
	let pinForm = $state({ current_password: '', new_pin: '' });
	let pwdError = $state('');
	let pinError = $state('');

	async function saveAppearance() {
		applyTheme(theme);
		applyAccent(accent);
		setNotificationMode(notifications);
		await api.patch('/auth/settings/', { theme, accent, notifications, login: loginName });
		if (auth.user) {
			auth.user.theme = theme;
			auth.user.accent = accent;
			auth.user.notifications = notifications;
			auth.user.login = loginName;
		}
		toast('Настройки сохранены');
	}

	function pickNotifications(value: NotificationMode) {
		notifications = value;
		setNotificationMode(value);
		toast('Пример уведомления');
	}

	function pickTheme(value: Theme) {
		theme = value;
		applyTheme(value);
	}
	function pickAccent(value: string) {
		accent = value;
		applyAccent(value);
	}

	async function changePassword() {
		pwdError = '';
		try {
			await api.post('/auth/settings/password/', pwd);
			pwd = { current_password: '', new_password: '', new_password_confirm: '' };
			toast('Пароль изменён');
		} catch (e) {
			pwdError = e instanceof ApiError ? e.message : 'Ошибка';
		}
	}

	async function changePin() {
		pinError = '';
		try {
			await api.post('/auth/settings/pin/', pinForm);
			pinForm = { current_password: '', new_pin: '' };
			toast('ПИН-код изменён');
		} catch (e) {
			pinError = e instanceof ApiError ? e.message : 'Ошибка';
		}
	}
</script>

<h1 class="page-title">Настройки</h1>
<p class="page-subtitle">Внешний вид и безопасность</p>

<div class="space-y-6">
	<div class="card">
		<h2 class="mb-4 text-lg font-bold">Внешний вид</h2>
		<div class="field">
			<span class="label">Тема</span>
			<div class="flex gap-2">
				{#each [['system', 'Системная'], ['light', 'Светлая'], ['dark', 'Тёмная']] as [value, title] (value)}
					<button
						class="btn"
						style={theme === value ? 'border-color: var(--accent); color: var(--accent);' : ''}
						onclick={() => pickTheme(value as Theme)}
					>
						{title}
					</button>
				{/each}
			</div>
		</div>
		<div class="field">
			<span class="label">Акцентный цвет</span>
			<div class="flex flex-wrap gap-2">
				{#each ACCENT_PRESETS as preset (preset.value)}
					<button
						aria-label={preset.name}
						title={preset.name}
						class="h-8 w-8 rounded-sm border-2"
						style={`background:${preset.value}; border-color:${accent === preset.value ? 'var(--text)' : 'transparent'}`}
						onclick={() => pickAccent(preset.value)}
					></button>
				{/each}
			</div>
		</div>
		<div class="field">
			<span class="label">Уведомления</span>
			<div class="flex gap-2">
				{#each [['popup', 'Всплывающие'], ['toast', 'Тосты']] as [value, title] (value)}
					<button
						class="btn"
						style={notifications === value ? 'border-color: var(--accent); color: var(--accent);' : ''}
						onclick={() => pickNotifications(value as NotificationMode)}
					>
						{title}
					</button>
				{/each}
			</div>
		</div>
		<div class="field">
			<label class="label" for="login">Логин</label>
			<input id="login" class="input" bind:value={loginName} />
		</div>
		<button class="btn btn-accent" onclick={saveAppearance}>Сохранить</button>
	</div>

	<div class="card">
		<h2 class="mb-4 text-lg font-bold">Смена пароля</h2>
		<div class="field">
			<label class="label" for="cp">Текущий пароль</label>
			<input id="cp" class="input" type="password" bind:value={pwd.current_password} />
		</div>
		<div class="field">
			<label class="label" for="np">Новый пароль</label>
			<input id="np" class="input" type="password" bind:value={pwd.new_password} />
		</div>
		<div class="field">
			<label class="label" for="np2">Повторите новый пароль</label>
			<input id="np2" class="input" type="password" bind:value={pwd.new_password_confirm} />
		</div>
		{#if pwdError}<p class="mb-3 text-sm text-danger">{pwdError}</p>{/if}
		<button class="btn btn-accent" onclick={changePassword}>Изменить пароль</button>
	</div>

	<div class="card">
		<h2 class="mb-4 text-lg font-bold">Смена ПИН-кода</h2>
		<div class="field">
			<label class="label" for="pcp">Текущий пароль</label>
			<input id="pcp" class="input" type="password" bind:value={pinForm.current_password} />
		</div>
		<div class="field">
			<label class="label" for="npin">Новый ПИН (4–8 цифр)</label>
			<input id="npin" class="input" inputmode="numeric" bind:value={pinForm.new_pin} />
		</div>
		{#if pinError}<p class="mb-3 text-sm text-danger">{pinError}</p>{/if}
		<button class="btn btn-accent" onclick={changePin}>Изменить ПИН</button>
	</div>
</div>
