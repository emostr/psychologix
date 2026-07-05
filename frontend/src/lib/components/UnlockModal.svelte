<script lang="ts">
	import { unlock } from '$lib/auth.svelte';
	import { ApiError } from '$lib/api';

	let pin = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: Event) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await unlock(pin);
			pin = '';
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка';
		} finally {
			busy = false;
		}
	}
</script>

<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 px-4">
	<div class="card w-full max-w-sm" style="border-left: 3px solid var(--accent);">
		<h2 class="page-title">Сессия заблокирована</h2>
		<p class="page-subtitle">Введите ПИН-код, чтобы продолжить</p>
		<form onsubmit={submit}>
			<div class="field">
				<input
					class="input text-center tracking-[0.5em]"
					inputmode="numeric"
					bind:value={pin}
					placeholder="••••"
					autocomplete="off"
				/>
			</div>
			{#if error}<p class="mb-3 text-sm text-danger">{error}</p>{/if}
			<button class="btn btn-accent w-full" disabled={busy}>{busy ? 'Проверка…' : 'Разблокировать'}</button>
		</form>
	</div>
</div>
