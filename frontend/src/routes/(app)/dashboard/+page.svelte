<script lang="ts">
	import { onMount } from 'svelte';
	import { api } from '$lib/api';
	import { plural, FORMS } from '$lib/plural';
	import Skeleton from '$lib/components/Skeleton.svelte';

	type Overview = {
		classes: number;
		tests: number;
		assignments: number;
		submissions: number;
		average_score: number | null;
	};

	let data = $state<Overview | null>(null);

	onMount(async () => {
		data = await api.get<Overview>('/analytics/overview/');
	});

	const cards = $derived(
		data
			? [
					{ label: plural(data.classes, FORMS.class), value: data.classes, href: '/classes' },
					{ label: plural(data.tests, FORMS.test), value: data.tests, href: '/tests' },
					{ label: plural(data.assignments, FORMS.assignment), value: data.assignments, href: '/assignments' },
					{ label: plural(data.submissions, FORMS.submission), value: data.submissions, href: '/analytics' }
				]
			: []
	);
</script>

<h1 class="page-title">Главная</h1>
<p class="page-subtitle">Обзор кабинета</p>

{#if data}
	<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
		{#each cards as card (card.label)}
			<a href={card.href} class="card transition-colors hover:border-accent">
				<p class="text-3xl font-bold">{card.value}</p>
				<p class="mt-1 text-sm text-text-muted">{card.label}</p>
			</a>
		{/each}
	</div>

	<div class="card mt-6">
		<p class="text-sm text-text-muted">Средний балл по школе</p>
		<p class="mt-2 text-2xl font-bold">
			{data.average_score !== null ? data.average_score.toFixed(1) : '—'}
		</p>
	</div>
{:else}
	<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
		{#each Array(4) as _, i (i)}
			<div class="card">
				<Skeleton class="h-8 w-12" />
				<Skeleton class="mt-2 h-4 w-20" />
			</div>
		{/each}
	</div>
	<div class="card mt-6">
		<Skeleton class="h-4 w-40" />
		<Skeleton class="mt-2 h-7 w-16" />
	</div>
{/if}
