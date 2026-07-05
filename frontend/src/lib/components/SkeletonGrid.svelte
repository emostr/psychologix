<script lang="ts">
	import Skeleton from './Skeleton.svelte';
	let { count = 6 }: { count?: number } = $props();
</script>

<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
	{#each Array(count) as _, i (i)}
		<div class="card">
			<div class="flex items-start justify-between">
				<div class="flex-1">
					<Skeleton class="h-6 w-20" />
					<Skeleton class="mt-2 h-4 w-28" />
				</div>
				<Skeleton class="h-5 w-16" />
			</div>
			<Skeleton class="mt-4 h-9 w-full" />
		</div>
	{/each}
</div>
