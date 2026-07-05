function extractMessage(data: unknown): string {
	if (typeof data === 'string') return data || 'Ошибка запроса';
	if (data && typeof data === 'object') {
		const d = data as Record<string, unknown>;
		if (typeof d.detail === 'string') return d.detail;
		const pick = (v: unknown): string | null => {
			if (Array.isArray(v) && v.length) return String(v[0]);
			if (typeof v === 'string') return v;
			return null;
		};
		const nonField = pick(d.non_field_errors);
		if (nonField) return nonField;
		for (const key of Object.keys(d)) {
			const message = pick(d[key]);
			if (message) return message;
		}
	}
	return 'Ошибка запроса';
}

export class ApiError extends Error {
	status: number;
	data: unknown;
	constructor(status: number, data: unknown) {
		super(extractMessage(data));
		this.status = status;
		this.data = data;
	}
}

function getCookie(name: string): string | null {
	const match = document.cookie.match(new RegExp('(^|; )' + name + '=([^;]*)'));
	return match ? decodeURIComponent(match[2]) : null;
}

let csrfSeeded = false;
async function ensureCsrf(): Promise<void> {
	if (csrfSeeded || getCookie('csrftoken')) {
		csrfSeeded = true;
		return;
	}
	await fetch('/api/auth/csrf/', { credentials: 'same-origin' });
	csrfSeeded = true;
}

type Options = { method?: string; body?: unknown };

async function request<T>(path: string, { method = 'GET', body }: Options = {}): Promise<T> {
	const unsafe = method !== 'GET' && method !== 'HEAD';
	if (unsafe) await ensureCsrf();

	const headers: Record<string, string> = {};
	if (body !== undefined) headers['Content-Type'] = 'application/json';
	if (unsafe) {
		const token = getCookie('csrftoken');
		if (token) headers['X-CSRFToken'] = token;
	}

	const res = await fetch('/api' + path, {
		method,
		headers,
		credentials: 'same-origin',
		body: body !== undefined ? JSON.stringify(body) : undefined
	});

	if (res.status === 423) {
		window.dispatchEvent(new CustomEvent('session-locked'));
	}

	const contentType = res.headers.get('Content-Type') ?? '';
	const payload = contentType.includes('application/json') ? await res.json() : await res.text();

	if (!res.ok) throw new ApiError(res.status, payload);
	return payload as T;
}

export const api = {
	get: <T>(path: string) => request<T>(path),
	post: <T>(path: string, body?: unknown) => request<T>(path, { method: 'POST', body }),
	patch: <T>(path: string, body?: unknown) => request<T>(path, { method: 'PATCH', body }),
	put: <T>(path: string, body?: unknown) => request<T>(path, { method: 'PUT', body }),
	del: <T>(path: string) => request<T>(path, { method: 'DELETE' })
};

export async function downloadPdf(path: string, body: unknown, filename: string): Promise<void> {
	await ensureCsrf();
	const res = await fetch('/api' + path, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') ?? '' },
		credentials: 'same-origin',
		body: JSON.stringify(body)
	});
	if (!res.ok) throw new ApiError(res.status, await res.text());
	const blob = await res.blob();
	const url = URL.createObjectURL(blob);
	const link = document.createElement('a');
	link.href = url;
	link.download = filename;
	link.click();
	URL.revokeObjectURL(url);
}
