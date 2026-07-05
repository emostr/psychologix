<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { api, ApiError } from '$lib/api';
	import { toast } from '$lib/toast';
	import Skeleton from '$lib/components/Skeleton.svelte';
	import { QUESTION_TYPE_LABELS, type Question, type QuestionType, type TestDetail } from '$lib/types';

	let { id }: { id?: number } = $props();

	let title = $state('');
	let description = $state('');
	let instructions = $state('');
	let isPublished = $state(false);
	let questions = $state<Question[]>([]);
	let interpretations = $state<TestDetail['interpretations']>([]);
	let error = $state('');
	let busy = $state(false);
	let loading = $state(true);

	onMount(async () => {
		if (!id) {
			loading = false;
			return;
		}
		const t = await api.get<TestDetail>(`/tests/${id}/`);
		title = t.title;
		description = t.description;
		instructions = t.instructions;
		isPublished = t.is_published;
		questions = t.questions;
		interpretations = t.interpretations;
		loading = false;
	});

	function addQuestion() {
		questions.push({
			text: '',
			order: questions.length,
			type: 'SINGLE_CHOICE',
			options: { choices: [{ text: '', score: 0 }] }
		});
	}
	function removeQuestion(index: number) {
		questions.splice(index, 1);
	}
	function onTypeChange(q: Question) {
		if (q.type === 'SINGLE_CHOICE' || q.type === 'MULTIPLE_CHOICE') {
			if (!q.options.choices) q.options = { choices: [{ text: '', score: 0 }] };
		} else if (q.type === 'SCALE') {
			q.options = { min: 1, max: 5, min_label: '', max_label: '' };
		} else {
			q.options = {};
		}
	}
	function addChoice(q: Question) {
		q.options.choices = [...(q.options.choices ?? []), { text: '', score: 0 }];
	}
	function removeChoice(q: Question, index: number) {
		q.options.choices?.splice(index, 1);
	}

	function addInterpretation() {
		interpretations.push({ min_score: 0, max_score: 0, text: '', order: interpretations.length });
	}
	function removeInterpretation(index: number) {
		interpretations.splice(index, 1);
	}

	async function save() {
		error = '';
		if (!title.trim()) return (error = 'Укажите название теста');
		busy = true;
		const payload = {
			title,
			description,
			instructions,
			is_published: isPublished,
			questions: questions.map((q, i) => ({ ...q, order: i })),
			interpretations: interpretations.map((it, i) => ({ ...it, order: i }))
		};
		try {
			if (id) await api.put(`/tests/${id}/`, payload);
			else await api.post('/tests/', payload);
			toast('Тест сохранён');
			goto('/tests');
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка сохранения';
		} finally {
			busy = false;
		}
	}

	const TYPES: QuestionType[] = ['SINGLE_CHOICE', 'MULTIPLE_CHOICE', 'SCALE', 'TEXT'];
</script>

{#if loading}
	<Skeleton class="h-8 w-64" />
	<div class="card mt-6">
		<Skeleton class="h-4 w-24" />
		<Skeleton class="mt-2 h-10 w-full" />
		<Skeleton class="mt-4 h-4 w-24" />
		<Skeleton class="mt-2 h-10 w-full" />
	</div>
	<Skeleton class="mt-4 h-32 w-full" />
{:else}
	<div class="mb-6 flex items-center justify-between">
		<h1 class="page-title">{id ? 'Редактирование теста' : 'Новый тест'}</h1>
		<div class="flex gap-2">
			<a class="btn" href="/tests">Отмена</a>
			<button class="btn btn-accent" onclick={save} disabled={busy}>{busy ? 'Сохранение…' : 'Сохранить'}</button>
		</div>
	</div>

	<div class="card mb-4">
		<div class="field">
			<label class="label" for="title">Название</label>
			<input id="title" class="input" bind:value={title} />
		</div>
		<div class="field">
			<label class="label" for="desc">Описание</label>
			<input id="desc" class="input" bind:value={description} />
		</div>
		<div class="field">
			<label class="label" for="instr">Инструкция для ученика</label>
			<textarea id="instr" class="textarea" rows="2" bind:value={instructions}></textarea>
		</div>
		<label class="flex items-center gap-2 text-sm">
			<input type="checkbox" bind:checked={isPublished} />
			Опубликован (доступен для назначения)
		</label>
	</div>

	<div class="mb-3 flex items-center justify-between">
		<h2 class="text-lg font-bold">Вопросы</h2>
		<button class="btn" onclick={addQuestion}>+ Вопрос</button>
	</div>

	<div class="space-y-4">
		{#each questions as q, qi (qi)}
			<div class="card">
				<div class="mb-3 flex items-center justify-between">
					<span class="badge">Вопрос {qi + 1}</span>
					<button class="text-sm text-danger" onclick={() => removeQuestion(qi)}>Удалить</button>
				</div>
				<div class="field">
					<textarea class="textarea" rows="2" bind:value={q.text} placeholder="Текст вопроса"></textarea>
				</div>
				<div class="field">
					<label class="label" for={`type-${qi}`}>Тип</label>
					<select id={`type-${qi}`} class="select" bind:value={q.type} onchange={() => onTypeChange(q)}>
						{#each TYPES as t (t)}<option value={t}>{QUESTION_TYPE_LABELS[t]}</option>{/each}
					</select>
				</div>

				{#if q.type === 'SINGLE_CHOICE' || q.type === 'MULTIPLE_CHOICE'}
					<div class="space-y-2">
						{#each q.options.choices ?? [] as choice, ci (ci)}
							<div class="flex gap-2">
								<input class="input flex-1" bind:value={choice.text} placeholder="Вариант ответа" />
								<input class="input w-24" type="number" bind:value={choice.score} placeholder="балл" />
								<button class="btn btn-ghost text-danger" onclick={() => removeChoice(q, ci)}>✕</button>
							</div>
						{/each}
						<button class="btn btn-ghost text-sm" onclick={() => addChoice(q)}>+ Вариант</button>
					</div>
				{:else if q.type === 'SCALE'}
					<div class="grid grid-cols-2 gap-3">
						<div class="field">
							<label class="label" for={`min-${qi}`}>Минимум</label>
							<input id={`min-${qi}`} class="input" type="number" bind:value={q.options.min} />
						</div>
						<div class="field">
							<label class="label" for={`max-${qi}`}>Максимум</label>
							<input id={`max-${qi}`} class="input" type="number" bind:value={q.options.max} />
						</div>
						<div class="field">
							<label class="label" for={`minl-${qi}`}>Подпись минимума</label>
							<input id={`minl-${qi}`} class="input" bind:value={q.options.min_label} />
						</div>
						<div class="field">
							<label class="label" for={`maxl-${qi}`}>Подпись максимума</label>
							<input id={`maxl-${qi}`} class="input" bind:value={q.options.max_label} />
						</div>
					</div>
				{:else}
					<p class="text-sm text-text-muted">Свободный текстовый ответ (без баллов).</p>
				{/if}
			</div>
		{/each}
	</div>

	<div class="mt-6 mb-3 flex items-center justify-between">
		<h2 class="text-lg font-bold">Интерпретации по баллам</h2>
		<button class="btn" onclick={addInterpretation}>+ Диапазон</button>
	</div>
	<div class="space-y-2">
		{#each interpretations as it, ii (ii)}
			<div class="card flex flex-wrap items-center gap-2">
				<input class="input w-20" type="number" bind:value={it.min_score} placeholder="от" />
				<input class="input w-20" type="number" bind:value={it.max_score} placeholder="до" />
				<input class="input min-w-40 flex-1" bind:value={it.text} placeholder="Интерпретация" />
				<button class="btn btn-ghost text-danger" onclick={() => removeInterpretation(ii)}>✕</button>
			</div>
		{/each}
	</div>

	{#if error}<p class="mt-4 text-sm text-danger">{error}</p>{/if}
{/if}
