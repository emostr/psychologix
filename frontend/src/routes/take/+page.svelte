<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { api, ApiError } from '$lib/api';
	import Skeleton from '$lib/components/Skeleton.svelte';

	type PublicQuestion = {
		id: number;
		text: string;
		type: 'SINGLE_CHOICE' | 'MULTIPLE_CHOICE' | 'SCALE' | 'TEXT';
		options: { choices?: { text: string }[]; min?: number; max?: number; min_label?: string; max_label?: string };
	};
	type PublicTest = {
		code: string;
		test: { id: number; title: string; description: string; instructions: string; questions: PublicQuestion[] };
	};

	let code = $state('');
	let data = $state<PublicTest | null>(null);
	let answers = $state<Record<number, any>>({});
	let loading = $state(true);
	let error = $state('');
	let busy = $state(false);
	let result = $state<{ score: number; interpretation: string } | null>(null);

	onMount(async () => {
		code = page.url.searchParams.get('code') ?? '';
		if (!code) {
			error = 'Код не указан';
			loading = false;
			return;
		}
		try {
			data = await api.get<PublicTest>(`/take/${code}/`);
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Код недействителен';
		} finally {
			loading = false;
		}
	});

	function toggleMulti(qid: number, index: number) {
		const list: number[] = answers[qid]?.option_indexes ?? [];
		answers[qid] = {
			option_indexes: list.includes(index) ? list.filter((i) => i !== index) : [...list, index]
		};
	}

	function range(min: number, max: number): number[] {
		const out = [];
		for (let i = min; i <= max; i++) out.push(i);
		return out;
	}

	async function submit() {
		if (!data) return;
		busy = true;
		error = '';
		const payload = {
			answers: data.test.questions.map((q) => ({ question_id: q.id, ...(answers[q.id] ?? {}) }))
		};
		try {
			result = await api.post(`/take/${code}/submit/`, payload);
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Не удалось отправить';
		} finally {
			busy = false;
		}
	}
</script>

<div class="mx-auto min-h-screen max-w-2xl px-4 py-10">
	{#if loading}
		<Skeleton class="h-8 w-56" />
		<Skeleton class="mt-2 h-4 w-40" />
		<div class="mt-4 space-y-4">
			{#each Array(3) as _, i (i)}
				<div class="card">
					<Skeleton class="h-5 w-3/4" />
					<Skeleton class="mt-3 h-9 w-full" />
				</div>
			{/each}
		</div>
	{:else if result}
		<div class="card text-center" style="border-left: 3px solid var(--accent);">
			<h1 class="page-title">Спасибо!</h1>
			<p class="page-subtitle">Ваши ответы отправлены анонимно</p>
			{#if result.interpretation}
				<p class="mb-2 text-lg font-semibold">{result.interpretation}</p>
			{/if}
			<p class="text-text-muted">Результат: {result.score}</p>
		</div>
	{:else if error && !data}
		<div class="card text-center">
			<h1 class="page-title">Упс</h1>
			<p class="text-text-muted">{error}</p>
		</div>
	{:else if data}
		<p class="mb-1 text-sm tracking-normal text-accent uppercase">Психолоджикс</p>
		<h1 class="page-title">{data.test.title}</h1>
		{#if data.test.description}<p class="text-text-muted">{data.test.description}</p>{/if}
		{#if data.test.instructions}
			<div class="card my-4 text-sm text-text-muted">{data.test.instructions}</div>
		{/if}

		<div class="space-y-4">
			{#each data.test.questions as q, qi (q.id)}
				<div class="card">
					<p class="mb-3 font-semibold">{qi + 1}. {q.text}</p>

					{#if q.type === 'SINGLE_CHOICE'}
						<div class="space-y-2">
							{#each q.options.choices ?? [] as choice, ci (ci)}
								<label class="flex items-center gap-2">
									<input type="radio" name={`q${q.id}`} onchange={() => (answers[q.id] = { option_index: ci })} />
									{choice.text}
								</label>
							{/each}
						</div>
					{:else if q.type === 'MULTIPLE_CHOICE'}
						<div class="space-y-2">
							{#each q.options.choices ?? [] as choice, ci (ci)}
								<label class="flex items-center gap-2">
									<input type="checkbox" onchange={() => toggleMulti(q.id, ci)} />
									{choice.text}
								</label>
							{/each}
						</div>
					{:else if q.type === 'SCALE'}
						<div class="flex flex-wrap items-center gap-2">
							{#if q.options.min_label}<span class="text-xs text-text-muted">{q.options.min_label}</span>{/if}
							{#each range(q.options.min ?? 1, q.options.max ?? 5) as v (v)}
								<button
									class="btn h-10 w-10"
									style={answers[q.id]?.scale_value === v ? 'border-color: var(--accent); color: var(--accent);' : ''}
									onclick={() => (answers[q.id] = { scale_value: v })}
								>
									{v}
								</button>
							{/each}
							{#if q.options.max_label}<span class="text-xs text-text-muted">{q.options.max_label}</span>{/if}
						</div>
					{:else}
						<textarea
							class="textarea"
							rows="3"
							oninput={(e) => (answers[q.id] = { text_value: e.currentTarget.value })}
							placeholder="Ваш ответ"
						></textarea>
					{/if}
				</div>
			{/each}
		</div>

		{#if error}<p class="mt-4 text-sm text-danger">{error}</p>{/if}
		<button class="btn btn-accent mt-6 w-full" onclick={submit} disabled={busy}>
			{busy ? 'Отправка…' : 'Отправить'}
		</button>
	{/if}
</div>
