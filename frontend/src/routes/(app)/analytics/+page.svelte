<script lang="ts">
	import { onMount } from 'svelte';
	import { api } from '$lib/api';
	import BarChart from '$lib/components/BarChart.svelte';
	import Skeleton from '$lib/components/Skeleton.svelte';

	type Overview = {
		classes: number;
		tests: number;
		assignments: number;
		submissions: number;
		total_students: number;
	};
	type TestRow = {
		id: number;
		title: string;
		max_score: number;
		submissions: number;
		average_score: number | null;
		average_percent: number | null;
	};
	type ClassRow = {
		class_id: number;
		name: string;
		number: number;
		student_count: number;
		submissions: number;
		coverage_percent: number;
		average_score: number | null;
		average_percent: number | null;
	};
	type ParallelRow = { number: number; submissions: number; average_percent: number | null };
	type Choice = { text: string; count: number; percent: number };
	type QuestionRow = {
		id: number;
		text: string;
		type: string;
		answered: number;
		choices?: Choice[];
		min?: number;
		max?: number;
		average_value?: number | null;
		average_percent?: number | null;
		samples?: string[];
	};
	type Detail = {
		test: { id: number; title: string };
		max_score: number;
		submissions: number;
		average_score: number | null;
		average_percent: number | null;
		by_class: ClassRow[];
		by_parallel: ParallelRow[];
		questions: QuestionRow[];
	};

	let overview = $state<Overview | null>(null);
	let tests = $state<TestRow[]>([]);
	let selectedId = $state<number | null>(null);
	let detail = $state<Detail | null>(null);
	let loading = $state(true);
	let detailLoading = $state(false);
	let sortBy = $state<'class' | 'score' | 'coverage'>('class');

	onMount(async () => {
		[overview, tests] = await Promise.all([
			api.get<Overview>('/analytics/overview/'),
			api.get<TestRow[]>('/analytics/tests/')
		]);
		loading = false;
		if (tests.length) selectTest(tests[0].id);
	});

	async function selectTest(id: number) {
		selectedId = id;
		detailLoading = true;
		detail = await api.get<Detail>(`/analytics/tests/${id}/`);
		detailLoading = false;
	}

	const sortedClasses = $derived(
		detail
			? [...detail.by_class].sort((a, b) => {
					if (sortBy === 'score') return (b.average_percent ?? -1) - (a.average_percent ?? -1);
					if (sortBy === 'coverage') return b.coverage_percent - a.coverage_percent;
					return a.number - b.number || a.name.localeCompare(b.name);
				})
			: []
	);

	const answered = $derived(detail ? detail.by_class.filter((c) => c.submissions > 0) : []);

	function fmtPercent(v: number | null | undefined): string {
		return v === null || v === undefined ? '—' : `${v}%`;
	}
</script>

<h1 class="page-title">Аналитика</h1>
<p class="page-subtitle">Анонимные результаты по тестам и классам. Баллы нормированы, шкалы — 0–100%.</p>

{#if loading}
	<div class="mb-6 grid gap-4 sm:grid-cols-4">
		{#each Array(4) as _, i (i)}
			<div class="card"><Skeleton class="h-4 w-24" /><Skeleton class="mt-2 h-7 w-16" /></div>
		{/each}
	</div>
	<div class="card"><Skeleton class="mb-4 h-6 w-48" /><Skeleton class="h-64 w-full" /></div>
{:else}
	{#if overview}
		<div class="mb-6 grid gap-4 sm:grid-cols-4">
			<div class="card"><p class="text-sm text-text-muted">Учеников всего</p><p class="mt-1 text-2xl font-bold">{overview.total_students}</p></div>
			<div class="card"><p class="text-sm text-text-muted">Тестов</p><p class="mt-1 text-2xl font-bold">{overview.tests}</p></div>
			<div class="card"><p class="text-sm text-text-muted">Назначений</p><p class="mt-1 text-2xl font-bold">{overview.assignments}</p></div>
			<div class="card"><p class="text-sm text-text-muted">Прохождений</p><p class="mt-1 text-2xl font-bold">{overview.submissions}</p></div>
		</div>
	{/if}

	<div class="card mb-6">
		<h2 class="mb-4 text-lg font-bold">Сравнение тестов, % от макс. балла</h2>
		{#if tests.some((t) => t.average_percent !== null)}
			<BarChart
				labels={tests.map((t) => t.title)}
				values={tests.map((t) => t.average_percent ?? 0)}
				label="% от макс."
				max={100}
			/>
		{:else}
			<p class="text-text-muted">Пока нет прохождений.</p>
		{/if}
	</div>

	{#if tests.length}
		<div class="card mb-6">
			<div class="mb-4 flex flex-wrap items-center justify-between gap-3">
				<h2 class="text-lg font-bold">Разбор по тесту</h2>
				<select class="select max-w-xs" bind:value={selectedId} onchange={() => selectedId !== null && selectTest(selectedId)}>
					{#each tests as t (t.id)}
						<option value={t.id}>{t.title}</option>
					{/each}
				</select>
			</div>

			{#if detailLoading}
				<Skeleton class="h-64 w-full" />
			{:else if detail}
				<div class="mb-5 grid gap-4 sm:grid-cols-3">
					<div class="rounded-sm border border-border p-3">
						<p class="text-sm text-text-muted">Средний балл</p>
						<p class="mt-1 text-xl font-bold">
							{detail.average_score ?? '—'} <span class="text-sm text-text-muted">/ {detail.max_score}</span>
						</p>
					</div>
					<div class="rounded-sm border border-border p-3">
						<p class="text-sm text-text-muted">Средний результат</p>
						<p class="mt-1 text-xl font-bold">{fmtPercent(detail.average_percent)}</p>
					</div>
					<div class="rounded-sm border border-border p-3">
						<p class="text-sm text-text-muted">Прохождений</p>
						<p class="mt-1 text-xl font-bold">{detail.submissions}</p>
					</div>
				</div>

				{#if answered.length}
					<h3 class="mb-3 font-semibold">Средний результат по классам, %</h3>
					<BarChart
						labels={answered.map((c) => c.name)}
						values={answered.map((c) => c.average_percent ?? 0)}
						label="% от макс."
						max={100}
					/>
				{/if}

				<div class="mt-6 mb-2 flex flex-wrap items-center justify-between gap-2">
					<h3 class="font-semibold">Классы</h3>
					<div class="flex gap-2 text-sm">
						<button class="btn btn-ghost" class:btn-accent={sortBy === 'class'} onclick={() => (sortBy = 'class')}>По классу</button>
						<button class="btn btn-ghost" class:btn-accent={sortBy === 'score'} onclick={() => (sortBy = 'score')}>По результату</button>
						<button class="btn btn-ghost" class:btn-accent={sortBy === 'coverage'} onclick={() => (sortBy = 'coverage')}>По покрытию</button>
					</div>
				</div>
				<div class="overflow-x-auto">
					<table class="w-full text-sm">
						<thead>
							<tr class="text-left text-text-muted">
								<th class="py-2">Класс</th>
								<th>Учеников</th>
								<th>Прохождений</th>
								<th>Покрытие</th>
								<th>Ср. балл</th>
								<th>Результат</th>
							</tr>
						</thead>
						<tbody>
							{#each sortedClasses as r (r.class_id)}
								<tr class="border-t border-border">
									<td class="py-2 font-semibold">{r.name}</td>
									<td>{r.student_count}</td>
									<td>{r.submissions}</td>
									<td>{r.coverage_percent}%</td>
									<td>{r.average_score ?? '—'}{r.average_score !== null ? ` / ${detail.max_score}` : ''}</td>
									<td>{fmtPercent(r.average_percent)}</td>
								</tr>
							{/each}
						</tbody>
					</table>
				</div>

				{#if detail.questions.length}
					<h3 class="mt-6 mb-3 font-semibold">Ответы по вопросам</h3>
					<div class="grid gap-3">
						{#each detail.questions as q (q.id)}
							<div class="rounded-sm border border-border p-3">
								<p class="mb-2 text-sm font-semibold">{q.text}</p>
								{#if q.choices}
									<div class="grid gap-1.5">
										{#each q.choices as c (c.text)}
											<div>
												<div class="flex justify-between text-xs text-text-muted">
													<span>{c.text}</span><span>{c.count} · {c.percent}%</span>
												</div>
												<div class="mt-1 h-2 rounded-sm bg-bg-secondary">
													<div class="h-2 rounded-sm" style="width: {c.percent}%; background: var(--accent);"></div>
												</div>
											</div>
										{/each}
									</div>
								{:else if q.type === 'SCALE'}
									<p class="text-sm">
										Среднее: <span class="font-semibold">{q.average_value ?? '—'}</span>
										<span class="text-text-muted"> ({q.min}–{q.max})</span>
										· <span class="font-semibold">{fmtPercent(q.average_percent)}</span>
									</p>
									{#if q.average_percent !== null && q.average_percent !== undefined}
										<div class="mt-2 h-2 rounded-sm bg-bg-secondary">
											<div class="h-2 rounded-sm" style="width: {q.average_percent}%; background: var(--accent);"></div>
										</div>
									{/if}
								{:else if q.samples}
									<p class="mb-2 text-xs text-text-muted">Ответов: {q.answered}</p>
									<div class="grid gap-1">
										{#each q.samples as s, i (i)}
											<p class="rounded-sm bg-bg-secondary px-2 py-1 text-sm">{s}</p>
										{/each}
										{#if !q.samples.length}<p class="text-sm text-text-muted">Нет текстовых ответов.</p>{/if}
									</div>
								{/if}
							</div>
						{/each}
					</div>
				{/if}
			{/if}
		</div>
	{/if}
{/if}
