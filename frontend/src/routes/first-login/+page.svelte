<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import QRCode from 'qrcode';
	import { api, ApiError } from '$lib/api';
	import { auth, refreshStatus } from '$lib/auth.svelte';

	onMount(() => {
		if (auth.initialized) goto('/login');
	});

	let step = $state(1);
	let loginName = $state('Наземнова');
	let password = $state('');
	let passwordConfirm = $state('');
	let pin = $state('');
	let totp = $state('');
	let secret = $state('');
	let qrDataUrl = $state('');
	let error = $state('');
	let busy = $state(false);

	async function startStep(event: Event) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			const res = await api.post<{ secret: string; otpauth_uri: string }>(
				'/auth/first-login/start/',
				{ login: loginName }
			);
			secret = res.secret;
			qrDataUrl = await QRCode.toDataURL(res.otpauth_uri, { margin: 1, width: 200 });
			step = 2;
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка';
		} finally {
			busy = false;
		}
	}

	function credentialsStep(event: Event) {
		event.preventDefault();
		error = '';
		if (password.length < 8) return (error = 'Пароль минимум 8 символов');
		if (password !== passwordConfirm) return (error = 'Пароли не совпадают');
		if (!/^\d{4,8}$/.test(pin)) return (error = 'ПИН — от 4 до 8 цифр');
		step = 3;
	}

	async function completeStep(event: Event) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await api.post('/auth/first-login/complete/', {
				password,
				password_confirm: passwordConfirm,
				pin,
				totp_code: totp
			});
			await refreshStatus();
			goto('/dashboard');
		} catch (e) {
			if (e instanceof ApiError) {
				error = e.message;
				const d = e.data as Record<string, unknown> | null;
				if (d && (d.password || d.password_confirm || d.non_field_errors)) step = 2;
			} else {
				error = 'Ошибка';
			}
		} finally {
			busy = false;
		}
	}
</script>

<div class="flex min-h-screen items-center justify-center px-4 py-10">
	<div class="card w-full max-w-md" style="border-left: 3px solid var(--accent);">
		<h1 class="page-title">Создание аккаунта</h1>
		<p class="page-subtitle">Шаг {step} из 3</p>

		{#if step === 1}
			<form onsubmit={startStep}>
				<div class="field">
					<label class="label" for="login">Логин</label>
					<input id="login" class="input" bind:value={loginName} />
				</div>
				{#if error}<p class="mb-3 text-sm text-danger">{error}</p>{/if}
				<button class="btn btn-accent w-full" disabled={busy}>Далее</button>
			</form>
		{:else if step === 2}
			<form onsubmit={credentialsStep}>
				<div class="field">
					<label class="label" for="pw">Пароль</label>
					<input id="pw" class="input" type="password" bind:value={password} autocomplete="new-password" />
				</div>
				<div class="field">
					<label class="label" for="pw2">Повторите пароль</label>
					<input id="pw2" class="input" type="password" bind:value={passwordConfirm} autocomplete="new-password" />
				</div>
				<div class="field">
					<label class="label" for="pin">ПИН-код (для разблокировки сессии)</label>
					<input id="pin" class="input" inputmode="numeric" bind:value={pin} placeholder="4–8 цифр" />
				</div>
				{#if error}<p class="mb-3 text-sm text-danger">{error}</p>{/if}
				<div class="flex gap-2">
					<button type="button" class="btn" onclick={() => (step = 1)}>Назад</button>
					<button class="btn btn-accent flex-1">Далее</button>
				</div>
			</form>
		{:else}
			<form onsubmit={completeStep}>
				<p class="mb-3 text-sm text-text-muted">
					Отсканируйте QR-код в Google Authenticator / Яндекс.Ключе и введите код.
				</p>
				{#if qrDataUrl}
					<div class="mb-3 flex justify-center">
						<img src={qrDataUrl} alt="QR" class="border border-border" />
					</div>
				{/if}
				<p class="mb-3 text-center text-xs break-all text-text-muted">Ключ: {secret}</p>
				<div class="field">
					<label class="label" for="code">Код из приложения</label>
					<input id="code" class="input" inputmode="numeric" maxlength="6" bind:value={totp} placeholder="000000" />
				</div>
				{#if error}<p class="mb-3 text-sm text-danger">{error}</p>{/if}
				<div class="flex gap-2">
					<button type="button" class="btn" onclick={() => (step = 2)}>Назад</button>
					<button class="btn btn-accent flex-1" disabled={busy}>{busy ? 'Создание…' : 'Завершить'}</button>
				</div>
			</form>
		{/if}

		<div class="mt-4 text-center text-sm">
			<a class="text-text-muted hover:text-accent" href="/login">Уже есть аккаунт? Войти</a>
		</div>
	</div>
</div>
