<script lang="ts">
	import { onMount } from 'svelte';
	import { api, ApiError } from '$lib/api';
	import { toast, confirmAction } from '$lib/toast';
	import { pluralize, FORMS } from '$lib/plural';
	import Modal from '$lib/components/Modal.svelte';
	import SkeletonGrid from '$lib/components/SkeletonGrid.svelte';
	import type { SchoolClass, Student, Note } from '$lib/types';

	let students = $state<Student[]>([]);
	let classes = $state<SchoolClass[]>([]);
	let loading = $state(true);

	let formOpen = $state(false);
	let editing = $state<Student | null>(null);
	let error = $state('');
	let form = $state({ first_name: '', last_name: '', school_class: null as number | null, date_of_birth: '' });

	let notesOpen = $state(false);
	let notesStudent = $state<Student | null>(null);
	let notes = $state<Note[]>([]);
	let newNote = $state('');

	async function load() {
		[students, classes] = await Promise.all([
			api.get<Student[]>('/students/'),
			api.get<SchoolClass[]>('/classes/')
		]);
		loading = false;
	}
	onMount(load);

	function openCreate() {
		editing = null;
		form = { first_name: '', last_name: '', school_class: null, date_of_birth: '' };
		error = '';
		formOpen = true;
	}
	function openEdit(s: Student) {
		editing = s;
		form = {
			first_name: s.first_name,
			last_name: s.last_name,
			school_class: s.school_class,
			date_of_birth: s.date_of_birth ?? ''
		};
		error = '';
		formOpen = true;
	}

	async function save() {
		error = '';
		const payload = { ...form, date_of_birth: form.date_of_birth || null };
		try {
			if (editing) await api.patch(`/students/${editing.id}/`, payload);
			else await api.post('/students/', payload);
			formOpen = false;
			toast('Сохранено');
			await load();
		} catch (e) {
			error = e instanceof ApiError ? e.message : 'Ошибка';
		}
	}

	async function remove(s: Student) {
		if (!(await confirmAction(`Удалить ученика ${s.full_name}?`))) return;
		await api.del(`/students/${s.id}/`);
		toast('Удалён');
		await load();
	}

	async function openNotes(s: Student) {
		notesStudent = s;
		newNote = '';
		notes = await api.get<Note[]>(`/notes/?student=${s.id}`);
		notesOpen = true;
	}
	async function addNote() {
		if (!newNote.trim() || !notesStudent) return;
		await api.post('/notes/', { student: notesStudent.id, text: newNote.trim() });
		newNote = '';
		notes = await api.get<Note[]>(`/notes/?student=${notesStudent.id}`);
		await load();
	}
	async function removeNote(note: Note) {
		await api.del(`/notes/${note.id}/`);
		if (notesStudent) notes = await api.get<Note[]>(`/notes/?student=${notesStudent.id}`);
		await load();
	}
</script>

<div class="mb-6 flex items-center justify-between">
	<div>
		<h1 class="page-title">Ученики</h1>
		<p class="text-text-muted">Те, кого вы ведёте лично — с заметками</p>
	</div>
	<button class="btn btn-accent" onclick={openCreate}>Добавить ученика</button>
</div>

{#if loading}
	<SkeletonGrid />
{:else if students.length === 0}
	<div class="card text-center text-text-muted">Список пуст.</div>
{:else}
	<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
		{#each students as s (s.id)}
			<div class="card">
				<div class="flex items-start justify-between">
					<div>
						<p class="text-lg font-bold">{s.full_name}</p>
						<p class="text-sm text-text-muted">{s.class_name ?? 'Без класса'}</p>
					</div>
					<span class="badge">{pluralize(s.notes_count, FORMS.note)}</span>
				</div>
				<div class="mt-4 flex flex-wrap gap-2">
					<button class="btn btn-accent" onclick={() => openNotes(s)}>Заметки</button>
					<button class="btn" onclick={() => openEdit(s)}>Изменить</button>
					<button class="btn btn-ghost text-danger" onclick={() => remove(s)}>Удалить</button>
				</div>
			</div>
		{/each}
	</div>
{/if}

<Modal title={editing ? 'Изменить ученика' : 'Новый ученик'} bind:open={formOpen}>
	<div class="grid grid-cols-2 gap-3">
		<div class="field">
			<label class="label" for="ln">Фамилия</label>
			<input id="ln" class="input" bind:value={form.last_name} />
		</div>
		<div class="field">
			<label class="label" for="fn">Имя</label>
			<input id="fn" class="input" bind:value={form.first_name} />
		</div>
	</div>
	<div class="field">
		<label class="label" for="cl">Класс</label>
		<select id="cl" class="select" bind:value={form.school_class}>
			<option value={null}>Не указан</option>
			{#each classes as c (c.id)}<option value={c.id}>{c.name}</option>{/each}
		</select>
	</div>
	<div class="field">
		<label class="label" for="dob">Дата рождения</label>
		<input id="dob" class="input" type="date" bind:value={form.date_of_birth} />
	</div>
	{#if error}<p class="text-sm text-danger">{error}</p>{/if}
	{#snippet footer()}
		<button class="btn" onclick={() => (formOpen = false)}>Отмена</button>
		<button class="btn btn-accent" onclick={save}>Сохранить</button>
	{/snippet}
</Modal>

<Modal title={notesStudent ? `Заметки — ${notesStudent.full_name}` : 'Заметки'} bind:open={notesOpen}>
	<div class="field">
		<textarea class="textarea" rows="3" bind:value={newNote} placeholder="Новая заметка"></textarea>
		<button class="btn btn-accent mt-2" onclick={addNote}>Добавить</button>
	</div>
	<div class="mt-2 space-y-2">
		{#each notes as note (note.id)}
			<div class="border border-border p-3" style="border-radius: var(--radius-card);">
				<p class="text-sm whitespace-pre-wrap">{note.text}</p>
				<div class="mt-2 flex items-center justify-between text-xs text-text-muted">
					<span>{new Date(note.created_at).toLocaleDateString('ru-RU')}</span>
					<button class="hover:text-danger" onclick={() => removeNote(note)}>Удалить</button>
				</div>
			</div>
		{:else}
			<p class="text-sm text-text-muted">Заметок пока нет.</p>
		{/each}
	</div>
</Modal>
