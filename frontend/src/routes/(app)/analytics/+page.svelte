<script lang="ts">
	import { onMount } from 'svelte';
	import { api } from '$lib/api';
	import BarChart from '$lib/components/BarChart.svelte';
	import Skeleton from '$lib/components/Skeleton.svelte';

	type ClassRow = {
		class_id: number;
		name: string;
		number: number;
		student_count: number;
		submissions: number;
		average_score: number | null;
		coverage_percent: number;
	};
	type ParallelRow = { number: number; student_count: number; submissions: number; average_score: number | null };
	type School = {
		total_students: number;
		submissions: number;
		average_score: number | null;
		by_test: { test: string; submissions: number; average_score: number | null }[];
	};

	let byClass = $state<ClassRow[]>([]);
	let byParallel = $state<ParallelRow[]>([]);
	let school = $state<School | null>(null);
	let loading = $state(true);

	onMount(async () => {
		[byClass, byParallel, school] = await Promise.all([
			api.get<ClassRow[]>('/analytics/classes/'),
			api.get<ParallelRow[]>('/analytics/parallels/'),
			api.get<School>('/analytics/school/')
		]);
		loading = false;
	});
</script>

<h1 class="page-title">Аналитика</h1>
<p class="page-subtitle">Анонимные результаты по классам, параллелям и школе</p>

{#if loading}
	<div class="mb-6 grid gap-4 sm:grid-cols-3">
		{#each Array(3) as _, i (i)}
			<div class="card"><Skeleton class="h-4 w-24" /><Skeleton class="mt-2 h-7 w-16" /></div>
		{/each}
	</div>
	<div class="card mb-6"><Skeleton class="mb-4 h-6 w-48" /><Skeleton class="h-64 w-full" /></div>
	<div class="card"><Skeleton class="mb-4 h-6 w-48" /><Skeleton class="h-64 w-full" /></div>
{:else}
	{#if school}
		<div class="mb-6 grid gap-4 sm:grid-cols-3">
			<div class="card"><p class="text-sm text-text-muted">Учеников всего</p><p class="mt-1 text-2xl font-bold">{school.total_students}</p></div>
			<div class="card"><p class="text-sm text-text-muted">Прохождений</p><p class="mt-1 text-2xl font-bold">{school.submissions}</p></div>
			<div class="card"><p class="text-sm text-text-muted">Средний балл</p><p class="mt-1 text-2xl font-bold">{school.average_score !== null ? school.average_score.toFixed(1) : '—'}</p></div>
		</div>
	{/if}

	<div class="card mb-6">
		<h2 class="mb-4 text-lg font-bold">Покрытие по классам, %</h2>
		{#if byClass.length}
			<BarChart labels={byClass.map((r) => r.name)} values={byClass.map((r) => r.coverage_percent)} label="Покрытие" />
		{:else}
			<p class="text-text-muted">Нет данных.</p>
		{/if}
	</div>

	<div class="card mb-6">
		<h2 class="mb-4 text-lg font-bold">Прохождения по параллелям</h2>
		{#if byParallel.length}
			<BarChart labels={byParallel.map((r) => `${r.number} кл.`)} values={byParallel.map((r) => r.submissions)} label="Прохождения" />
		{:else}
			<p class="text-text-muted">Нет данных.</p>
		{/if}
	</div>

	<div class="card">
		<h2 class="mb-4 text-lg font-bold">Средний балл по классам</h2>
		<div class="overflow-x-auto">
			<table class="w-full text-sm">
				<thead>
					<tr class="text-left text-text-muted">
						<th class="py-2">Класс</th>
						<th>Учеников</th>
						<th>Прохождений</th>
						<th>Покрытие</th>
						<th>Средний балл</th>
					</tr>
				</thead>
				<tbody>
					{#each byClass as r (r.class_id)}
						<tr class="border-t border-border">
							<td class="py-2 font-semibold">{r.name}</td>
							<td>{r.student_count}</td>
							<td>{r.submissions}</td>
							<td>{r.coverage_percent}%</td>
							<td>{r.average_score !== null ? r.average_score.toFixed(1) : '—'}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
{/if}
