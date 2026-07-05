<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { auth } from '$lib/auth.svelte';

	onMount(() => {
		if (!auth.initialized) goto('/first-login');
		else if (!auth.authenticated) goto('/login');
		else goto('/dashboard');
	});
</script>

<div class="flex min-h-screen items-center justify-center text-text-muted">Перенаправление…</div>
