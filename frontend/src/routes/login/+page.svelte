<script lang="ts">
	import { goto } from '$app/navigation';
	import { auth, login } from '$lib/auth.svelte';
	import { ApiError } from '$lib/api';

	let loginName = $state('Наземнова');
	let password = $state('');
	let totp = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: Event) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await login(loginName, password, totp);
			goto('/dashboard');
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Не удалось войти';
		} finally {
			busy = false;
		}
	}
</script>

<div class="flex min-h-screen items-center justify-center px-4">
	<div class="card w-full max-w-md" style="border-left: 3px solid var(--accent);">
		<h1 class="page-title">Вход</h1>
		<p class="page-subtitle">Кабинет школьного психолога</p>

		<form onsubmit={submit}>
			<div class="field">
				<label class="label" for="login">Логин</label>
				<input id="login" class="input" bind:value={loginName} autocomplete="username" />
			</div>
			<div class="field">
				<label class="label" for="password">Пароль</label>
				<input id="password" class="input" type="password" bind:value={password} autocomplete="current-password" />
			</div>
			<div class="field">
				<label class="label" for="totp">Код из приложения</label>
				<input id="totp" class="input" bind:value={totp} inputmode="numeric" maxlength="6" placeholder="000000" />
			</div>

			{#if error}
				<p class="mb-3 text-sm text-danger">{error}</p>
			{/if}

			<button class="btn btn-accent w-full" disabled={busy}>{busy ? 'Вход…' : 'Войти'}</button>
		</form>

		{#if !auth.initialized}
			<div class="mt-4 text-center text-sm">
				<a class="text-text-muted hover:text-accent" href="/first-login">Первый вход</a>
			</div>
		{/if}
	</div>
</div>
