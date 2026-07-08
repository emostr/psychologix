from .models import QuestionType


def question_max_score(question) -> int:
    options = question.options if isinstance(question.options, dict) else {}
    if question.type == QuestionType.SINGLE_CHOICE:
        scores = [int(c.get("score", 0)) for c in options.get("choices") or []]
        return max(scores) if scores else 0
    if question.type == QuestionType.MULTIPLE_CHOICE:
        return sum(
            int(c.get("score", 0))
            for c in options.get("choices") or []
            if int(c.get("score", 0)) > 0
        )
    if question.type == QuestionType.SCALE:
        return int(options.get("max", 0) or 0)
    return 0


def test_max_score(questions) -> int:
    return sum(question_max_score(q) for q in questions)


def _choice(options, index):
    choices = options.get("choices") if isinstance(options, dict) else None
    if not choices or index is None or index < 0 or index >= len(choices):
        return None
    return choices[index]


def score_submission(questions, answers):
    answer_by_question = {a.get("question_id"): a for a in answers}
    total = 0
    detailed = []

    for question in questions:
        answer = answer_by_question.get(question.id)
        answer_text = ""

        if answer:
            options = question.options if isinstance(question.options, dict) else {}
            if question.type == QuestionType.SINGLE_CHOICE:
                choice = _choice(options, answer.get("option_index"))
                if choice:
                    total += int(choice.get("score", 0))
                    answer_text = str(choice.get("text", ""))
            elif question.type == QuestionType.MULTIPLE_CHOICE:
                texts = []
                for index in answer.get("option_indexes", []) or []:
                    choice = _choice(options, index)
                    if choice:
                        total += int(choice.get("score", 0))
                        texts.append(str(choice.get("text", "")))
                answer_text = ", ".join(t for t in texts if t)
            elif question.type == QuestionType.SCALE:
                value = answer.get("scale_value")
                if value is not None:
                    total += int(value)
                    answer_text = str(value)
            elif question.type == QuestionType.TEXT:
                answer_text = str(answer.get("text_value", ""))

        detailed.append(
            {
                "question_id": question.id,
                "question_text": question.text,
                "type": question.type,
                "answer_text": answer_text,
            }
        )

    return total, detailed


def pick_interpretation(interpretations, score):
    for interpretation in interpretations:
        if interpretation.min_score <= score <= interpretation.max_score:
            return interpretation.text
    return ""
