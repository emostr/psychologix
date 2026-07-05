<script lang="ts">
	import Skeleton from './Skeleton.svelte';
	let { count = 4 }: { count?: number } = $props();
</script>

<div class="space-y-3">
	{#each Array(count) as _, i (i)}
		<div class="card flex items-center justify-between">
			<div class="flex-1">
				<Skeleton class="h-5 w-40" />
				<Skeleton class="mt-2 h-4 w-24" />
			</div>
			<Skeleton class="h-9 w-24" />
		</div>
	{/each}
</div>
