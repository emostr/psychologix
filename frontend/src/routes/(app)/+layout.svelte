<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { auth, logout } from '$lib/auth.svelte';
	import { NAV, ICONS } from '$lib/nav';
	import UnlockModal from '$lib/components/UnlockModal.svelte';

	let { children } = $props();
	let mobileOpen = $state(false);

	onMount(() => {
		if (!auth.authenticated) {
			goto('/login');
			return;
		}
		const onLocked = () => (auth.unlocked = false);
		window.addEventListener('session-locked', onLocked);
		return () => window.removeEventListener('session-locked', onLocked);
	});

	function isActive(href: string): boolean {
		if (href === '/dashboard') return page.url.pathname === '/dashboard';
		return page.url.pathname.startsWith(href);
	}

	async function onLogout() {
		await logout();
		goto('/login');
	}
</script>

{#if auth.authenticated}
	<div class="flex min-h-screen">
		<aside
			class="fixed top-0 z-40 flex h-screen w-60 flex-col border-r border-border bg-bg-card transition-transform md:sticky md:translate-x-0"
			class:-translate-x-full={!mobileOpen}
		>
			<div class="border-b border-border px-5 py-5">
				<p class="text-xs tracking-normal text-accent uppercase">Психолоджикс</p>
				<p class="mt-1 text-sm text-text-muted">{auth.user?.login ?? ''}</p>
			</div>
			<nav class="flex-1 overflow-y-auto p-3">
				{#each NAV as item (item.href)}
					<a
						href={item.href}
						onclick={() => (mobileOpen = false)}
						class="mb-1 flex items-center gap-3 rounded-sm px-3 py-2 text-sm transition-colors"
						class:bg-bg-secondary={isActive(item.href)}
						style={isActive(item.href) ? 'color: var(--accent); border-left: 2px solid var(--accent);' : 'border-left: 2px solid transparent;'}
					>
						<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
							<path d={ICONS[item.icon]} />
						</svg>
						{item.label}
					</a>
				{/each}
			</nav>
			<div class="border-t border-border p-3">
				<button class="btn btn-ghost w-full" onclick={onLogout}>Выйти</button>
			</div>
		</aside>

		{#if mobileOpen}
			<button
				aria-label="Закрыть меню"
				class="fixed inset-0 z-30 bg-black/50 md:hidden"
				onclick={() => (mobileOpen = false)}
			></button>
		{/if}

		<div class="flex min-w-0 flex-1 flex-col">
			<header class="flex items-center gap-3 border-b border-border p-4 md:hidden">
				<button class="btn btn-ghost" onclick={() => (mobileOpen = true)} aria-label="Меню">☰</button>
				<span class="text-accent">Психолоджикс</span>
			</header>
			<main class="mx-auto w-full max-w-6xl flex-1 p-6">
				{@render children()}
			</main>
		</div>
	</div>

	{#if !auth.unlocked}
		<UnlockModal />
	{/if}
{/if}
