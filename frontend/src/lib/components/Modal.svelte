<script lang="ts">
	import type { Snippet } from 'svelte';

	let {
		title,
		open = $bindable(false),
		children,
		footer
	}: { title: string; open: boolean; children: Snippet; footer?: Snippet } = $props();
</script>

{#if open}
	<div class="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/70 px-4 py-10">
		<div class="card w-full max-w-lg" style="border-left: 3px solid var(--accent);">
			<div class="mb-4 flex items-center justify-between">
				<h2 class="text-xl font-bold">{title}</h2>
				<button class="text-text-muted hover:text-accent" onclick={() => (open = false)} aria-label="Закрыть">✕</button>
			</div>
			{@render children()}
			{#if footer}
				<div class="mt-5 flex justify-end gap-2">{@render footer()}</div>
			{/if}
		</div>
	</div>
{/if}
