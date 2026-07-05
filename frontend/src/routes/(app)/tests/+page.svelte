<script lang="ts">
	import { onMount } from 'svelte';
	import { api } from '$lib/api';
	import { toast, confirmAction } from '$lib/toast';
	import { pluralize, FORMS } from '$lib/plural';
	import SkeletonList from '$lib/components/SkeletonList.svelte';
	import type { TestListItem } from '$lib/types';

	let tests = $state<TestListItem[]>([]);
	let loading = $state(true);

	async function load() {
		tests = await api.get<TestListItem[]>('/tests/');
		loading = false;
	}
	onMount(load);

	async function remove(t: TestListItem) {
		if (!(await confirmAction(`Удалить тест «${t.title}»?`))) return;
		await api.del(`/tests/${t.id}/`);
		toast('Тест удалён');
		await load();
	}
</script>

<div class="mb-6 flex items-center justify-between">
	<div>
		<h1 class="page-title">Тесты</h1>
		<p class="text-text-muted">Конструктор опросников и интерпретаций</p>
	</div>
	<a class="btn btn-accent" href="/tests/new">Создать тест</a>
</div>

{#if loading}
	<SkeletonList />
{:else if tests.length === 0}
	<div class="card text-center text-text-muted">Тестов пока нет.</div>
{:else}
	<div class="space-y-3">
		{#each tests as t (t.id)}
			<div class="card flex items-center justify-between">
				<div>
					<div class="flex items-center gap-2">
						<p class="text-lg font-bold">{t.title}</p>
						<span class="badge">{t.is_published ? 'Опубликован' : 'Черновик'}</span>
					</div>
					<p class="text-sm text-text-muted">{pluralize(t.questions_count, FORMS.question)}</p>
				</div>
				<div class="flex gap-2">
					<a class="btn" href={`/tests/${t.id}`}>Открыть</a>
					<button class="btn btn-ghost text-danger" onclick={() => remove(t)}>Удалить</button>
				</div>
			</div>
		{/each}
	</div>
{/if}
