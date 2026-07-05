<script lang="ts">
	import './layout.css';
	import favicon from '$lib/assets/favicon.svg';
	import { onMount } from 'svelte';
	import { initTheme } from '$lib/theme';
	import { refreshStatus } from '$lib/auth.svelte';
	import Skeleton from '$lib/components/Skeleton.svelte';

	let { children } = $props();
	let ready = $state(false);

	onMount(async () => {
		initTheme();
		try {
			await refreshStatus();
		} catch {
			/* status endpoint is public; ignore transient errors */
		}
		ready = true;
	});
</script>

<svelte:head>
	<title>Психолоджикс</title>
	<link rel="icon" href={favicon} />
</svelte:head>

{#if ready}
	{@render children()}
{:else}
	<div class="flex min-h-screen items-center justify-center px-4">
		<div class="card w-full max-w-md" style="border-left: 3px solid var(--accent);">
			<Skeleton class="h-4 w-28" />
			<Skeleton class="mt-3 h-7 w-52" />
			<Skeleton class="mt-4 h-10 w-full" />
			<Skeleton class="mt-3 h-10 w-full" />
		</div>
	</div>
{/if}
