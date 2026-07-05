export type SchoolClass = {
	id: number;
	number: number;
	letter: string;
	name: string;
	student_count: number;
	homeroom_teacher: string;
	submissions_count: number;
	created_at: string;
};

export type Student = {
	id: number;
	first_name: string;
	last_name: string;
	full_name: string;
	school_class: number | null;
	class_name: string | null;
	date_of_birth: string | null;
	notes_count: number;
	created_at: string;
};

export type Note = {
	id: number;
	student: number;
	text: string;
	created_at: string;
	updated_at: string;
};

export type QuestionType = 'SINGLE_CHOICE' | 'MULTIPLE_CHOICE' | 'SCALE' | 'TEXT';

export type Choice = { text: string; score: number };

export type Question = {
	id?: number;
	text: string;
	order: number;
	type: QuestionType;
	options: { choices?: Choice[]; min?: number; max?: number; min_label?: string; max_label?: string };
};

export type Interpretation = {
	id?: number;
	min_score: number;
	max_score: number;
	text: string;
	order: number;
};

export type TestListItem = {
	id: number;
	title: string;
	description: string;
	is_published: boolean;
	questions_count: number;
	created_at: string;
	updated_at: string;
};

export type TestDetail = {
	id: number;
	title: string;
	description: string;
	instructions: string;
	is_published: boolean;
	questions: Question[];
	interpretations: Interpretation[];
};

export type Assignment = {
	id: number;
	test: number;
	test_title: string;
	school_class: number;
	class_name: string;
	deadline: string | null;
	codes_left: number;
	submissions_count: number;
	created_at: string;
};

export const QUESTION_TYPE_LABELS: Record<QuestionType, string> = {
	SINGLE_CHOICE: 'Один вариант',
	MULTIPLE_CHOICE: 'Несколько вариантов',
	SCALE: 'Шкала',
	TEXT: 'Текст'
};
