import Swal from 'sweetalert2-neutral';

export type NotificationMode = 'popup' | 'toast';

const base = {
	background: 'var(--bg-card)',
	color: 'var(--text)',
	confirmButtonColor: 'var(--accent)',
	customClass: { popup: 'psy-swal' }
};

export function setNotificationMode(mode: NotificationMode): void {
	localStorage.setItem('notifications', mode);
}

function mode(): NotificationMode {
	return localStorage.getItem('notifications') === 'toast' ? 'toast' : 'popup';
}

export function toast(title: string, icon: 'success' | 'error' | 'info' = 'success'): void {
	if (mode() === 'toast') {
		Swal.fire({
			...base,
			toast: true,
			position: 'top-end',
			showConfirmButton: false,
			timer: 2600,
			timerProgressBar: true,
			icon,
			title
		});
	} else {
		Swal.fire({
			...base,
			position: 'center',
			showConfirmButton: false,
			timer: 1800,
			timerProgressBar: true,
			icon,
			title
		});
	}
}

export async function confirmAction(title: string, text = ''): Promise<boolean> {
	const result = await Swal.fire({
		...base,
		icon: 'warning',
		title,
		text,
		showCancelButton: true,
		confirmButtonText: 'Да',
		cancelButtonText: 'Отмена',
		cancelButtonColor: 'var(--bg-secondary)'
	});
	return result.isConfirmed;
}

export function errorToast(message: string): void {
	toast(message, 'error');
}
