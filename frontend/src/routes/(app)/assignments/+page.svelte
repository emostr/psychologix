<script lang="ts">
	import { onMount } from 'svelte';
	import { api, ApiError, downloadPdf } from '$lib/api';
	import { toast, confirmAction } from '$lib/toast';
	import { pluralize, FORMS } from '$lib/plural';
	import Modal from '$lib/components/Modal.svelte';
	import SkeletonList from '$lib/components/SkeletonList.svelte';
	import type { Assignment, SchoolClass, TestListItem } from '$lib/types';

	let assignments = $state<Assignment[]>([]);
	let tests = $state<TestListItem[]>([]);
	let classes = $state<SchoolClass[]>([]);
	let loading = $state(true);

	let createOpen = $state(false);
	let error = $state('');
	let form = $state({ test: 0, class_ids: [] as number[], deadline: '' });

	let selected = $state<number[]>([]);

	async function load() {
		[assignments, tests, classes] = await Promise.all([
			api.get<Assignment[]>('/assignments/'),
			api.get<TestListItem[]>('/tests/'),
			api.get<SchoolClass[]>('/classes/')
		]);
		loading = false;
	}
	onMount(load);

	const publishedTests = $derived(tests.filter((t) => t.is_published));

	function openCreate() {
		form = { test: publishedTests[0]?.id ?? 0, class_ids: [], deadline: '' };
		error = '';
		createOpen = true;
	}

	function toggleClass(id: number) {
		form.class_ids = form.class_ids.includes(id)
			? form.class_ids.filter((c) => c !== id)
			: [...form.class_ids, id];
	}

	async function create() {
		error = '';
		if (!form.test) return (error = 'Выберите тест');
		if (form.class_ids.length === 0) return (error = 'Выберите хотя бы один класс');
		try {
			await api.post('/assignments/', {
				test: form.test,
				class_ids: form.class_ids,
				deadline: form.deadline || null
			});
			createOpen = false;
			toast('Назначение создано, коды сгенерированы');
			await load();
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка';
		}
	}

	async function remove(a: Assignment) {
		if (!(await confirmAction(`Удалить назначение «${a.test_title}» → ${a.class_name}?`, 'Коды станут недействительны'))) return;
		await api.del(`/assignments/${a.id}/`);
		toast('Удалено');
		selected = selected.filter((id) => id !== a.id);
		await load();
	}

	function toggleSelected(id: number) {
		selected = selected.includes(id) ? selected.filter((s) => s !== id) : [...selected, id];
	}

	async function printSelected() {
		if (selected.length === 0) return;
		try {
			await downloadPdf('/assignments/print/', { assignment_ids: selected }, 'qr-codes.pdf');
			toast('PDF сформирован');
		} catch {
			toast('Не удалось сформировать PDF', 'error');
		}
	}
</script>

<div class="mb-6 flex flex-wrap items-center justify-between gap-3">
	<div>
		<h1 class="page-title">Назначения</h1>
		<p class="text-text-muted">Назначайте тесты классам и печатайте QR-коды</p>
	</div>
	<div class="flex gap-2">
		<button class="btn" onclick={printSelected} disabled={selected.length === 0}>
			Печать выбранных ({selected.length})
		</button>
		<button class="btn btn-accent" onclick={openCreate}>Новое назначение</button>
	</div>
</div>

{#if loading}
	<SkeletonList />
{:else if assignments.length === 0}
	<div class="card text-center text-text-muted">Назначений пока нет.</div>
{:else}
	<div class="space-y-3">
		{#each assignments as a (a.id)}
			<div class="card flex flex-wrap items-center justify-between gap-3">
				<label class="flex items-center gap-3">
					<input type="checkbox" checked={selected.includes(a.id)} onchange={() => toggleSelected(a.id)} />
					<span>
						<span class="font-bold">{a.test_title}</span>
						<span class="text-text-muted"> → {a.class_name}</span>
					</span>
				</label>
				<div class="flex items-center gap-3 text-sm text-text-muted">
					<span class="badge">{pluralize(a.codes_left, FORMS.code)}</span>
					<span class="badge">{pluralize(a.submissions_count, FORMS.passed)}</span>
					<button class="hover:text-danger" onclick={() => remove(a)}>Удалить</button>
				</div>
			</div>
		{/each}
	</div>
{/if}

<Modal title="Новое назначение" bind:open={createOpen}>
	<div class="field">
		<label class="label" for="test">Тест</label>
		{#if publishedTests.length === 0}
			<p class="text-sm text-danger">Нет опубликованных тестов. Сначала опубликуйте тест.</p>
		{:else}
			<select id="test" class="select" bind:value={form.test}>
				{#each publishedTests as t (t.id)}<option value={t.id}>{t.title}</option>{/each}
			</select>
		{/if}
	</div>
	<div class="field">
		<span class="label">Классы</span>
		<div class="grid grid-cols-3 gap-2 sm:grid-cols-4">
			{#each classes as c (c.id)}
				<label class="flex items-center gap-2 border border-border px-2 py-1 text-sm" style="border-radius: var(--radius-card);">
					<input type="checkbox" checked={form.class_ids.includes(c.id)} onchange={() => toggleClass(c.id)} />
					{c.name}
				</label>
			{/each}
		</div>
	</div>
	<div class="field">
		<label class="label" for="deadline">Срок (необязательно)</label>
		<input id="deadline" class="input" type="date" bind:value={form.deadline} />
	</div>
	{#if error}<p class="text-sm text-danger">{error}</p>{/if}
	{#snippet footer()}
		<button class="btn" onclick={() => (createOpen = false)}>Отмена</button>
		<button class="btn btn-accent" onclick={create}>Создать</button>
	{/snippet}
</Modal>
