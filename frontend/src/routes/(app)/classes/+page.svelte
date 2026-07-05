<script lang="ts">
	import { onMount } from 'svelte';
	import { api, ApiError } from '$lib/api';
	import { toast, confirmAction } from '$lib/toast';
	import { pluralize, FORMS } from '$lib/plural';
	import Modal from '$lib/components/Modal.svelte';
	import SkeletonGrid from '$lib/components/SkeletonGrid.svelte';
	import type { SchoolClass } from '$lib/types';

	const LETTERS = 'АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЭЮЯ'.split('');
	const NUMBERS = Array.from({ length: 11 }, (_, i) => i + 1);

	let classes = $state<SchoolClass[]>([]);
	let loading = $state(true);
	let modalOpen = $state(false);
	let editing = $state<SchoolClass | null>(null);
	let error = $state('');

	let form = $state({ number: 1, letter: 'А', student_count: 25, homeroom_teacher: '' });

	async function load() {
		classes = await api.get<SchoolClass[]>('/classes/');
		loading = false;
	}
	onMount(load);

	function openCreate() {
		editing = null;
		form = { number: 1, letter: 'А', student_count: 25, homeroom_teacher: '' };
		error = '';
		modalOpen = true;
	}

	function openEdit(item: SchoolClass) {
		editing = item;
		form = {
			number: item.number,
			letter: item.letter,
			student_count: item.student_count,
			homeroom_teacher: item.homeroom_teacher
		};
		error = '';
		modalOpen = true;
	}

	async function save() {
		error = '';
		try {
			if (editing) await api.patch(`/classes/${editing.id}/`, form);
			else await api.post('/classes/', form);
			modalOpen = false;
			toast('Сохранено');
			await load();
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка';
		}
	}

	async function remove(item: SchoolClass) {
		if (!(await confirmAction(`Удалить класс ${item.name}?`, 'Действие необратимо'))) return;
		await api.del(`/classes/${item.id}/`);
		toast('Класс удалён');
		await load();
	}
</script>

<div class="mb-6 flex items-center justify-between">
	<div>
		<h1 class="page-title">Классы</h1>
		<p class="text-text-muted">Создавайте классы и указывайте число учеников для печати кодов</p>
	</div>
	<button class="btn btn-accent" onclick={openCreate}>Добавить класс</button>
</div>

{#if loading}
	<SkeletonGrid />
{:else if classes.length === 0}
	<div class="card text-center text-text-muted">Пока нет классов. Добавьте первый.</div>
{:else}
	<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
		{#each classes as item (item.id)}
			<div class="card">
				<div class="flex items-start justify-between">
					<div>
						<p class="text-2xl font-bold">{item.name}</p>
						<p class="text-sm text-text-muted">{pluralize(item.student_count, FORMS.student)}</p>
					</div>
					<span class="badge">{pluralize(item.submissions_count, FORMS.submission)}</span>
				</div>
				{#if item.homeroom_teacher}
					<p class="mt-3 text-sm text-text-muted">Кл. рук.: {item.homeroom_teacher}</p>
				{/if}
				<div class="mt-4 flex gap-2">
					<button class="btn flex-1" onclick={() => openEdit(item)}>Изменить</button>
					<button class="btn btn-ghost text-danger" onclick={() => remove(item)}>Удалить</button>
				</div>
			</div>
		{/each}
	</div>
{/if}

<Modal title={editing ? 'Изменить класс' : 'Новый класс'} bind:open={modalOpen}>
	<div class="grid grid-cols-2 gap-3">
		<div class="field">
			<label class="label" for="num">Номер</label>
			<select id="num" class="select" bind:value={form.number}>
				{#each NUMBERS as n (n)}<option value={n}>{n}</option>{/each}
			</select>
		</div>
		<div class="field">
			<label class="label" for="let">Буква</label>
			<select id="let" class="select" bind:value={form.letter}>
				{#each LETTERS as l (l)}<option value={l}>{l}</option>{/each}
			</select>
		</div>
	</div>
	<div class="field">
		<label class="label" for="cnt">Количество учеников</label>
		<input id="cnt" class="input" type="number" min="1" max="60" bind:value={form.student_count} />
	</div>
	<div class="field">
		<label class="label" for="teacher">Классный руководитель</label>
		<input id="teacher" class="input" bind:value={form.homeroom_teacher} placeholder="ФИО" />
	</div>
	{#if error}<p class="text-sm text-danger">{error}</p>{/if}
	{#snippet footer()}
		<button class="btn" onclick={() => (modalOpen = false)}>Отмена</button>
		<button class="btn btn-accent" onclick={save}>Сохранить</button>
	{/snippet}
</Modal>
