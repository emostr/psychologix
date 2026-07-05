<script lang="ts">
	let { class: klass = '' }: { class?: string } = $props();
</script>

<div class="animate-pulse rounded-sm bg-bg-secondary {klass}" aria-hidden="true"></div>
