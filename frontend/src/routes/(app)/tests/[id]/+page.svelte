<script lang="ts">
	import { page } from '$app/state';
	import TestBuilder from '$lib/components/TestBuilder.svelte';

	const id = Number(page.params.id);
</script>

<TestBuilder {id} />
