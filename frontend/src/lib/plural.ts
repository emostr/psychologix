export type PluralForms = [one: string, few: string, many: string];

export function plural(n: number, forms: PluralForms): string {
	const abs = Math.abs(n);
	const mod10 = abs % 10;
	const mod100 = abs % 100;
	if (mod10 === 1 && mod100 !== 11) return forms[0];
	if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return forms[1];
	return forms[2];
}

export function pluralize(n: number, forms: PluralForms): string {
	return `${n} ${plural(n, forms)}`;
}

export const FORMS = {
	student: ['ученик', 'ученика', 'учеников'] as PluralForms,
	class: ['класс', 'класса', 'классов'] as PluralForms,
	test: ['тест', 'теста', 'тестов'] as PluralForms,
	question: ['вопрос', 'вопроса', 'вопросов'] as PluralForms,
	assignment: ['назначение', 'назначения', 'назначений'] as PluralForms,
	submission: ['прохождение', 'прохождения', 'прохождений'] as PluralForms,
	note: ['заметка', 'заметки', 'заметок'] as PluralForms,
	code: ['код', 'кода', 'кодов'] as PluralForms,
	passed: ['пройдено', 'пройдено', 'пройдено'] as PluralForms
};
