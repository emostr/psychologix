<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip } from 'chart.js';

	Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip);

	let {
		labels,
		values,
		label = '',
		max = undefined
	}: { labels: string[]; values: number[]; label?: string; max?: number } = $props();

	let canvas: HTMLCanvasElement;
	let chart: Chart | null = null;

	function accent(): string {
		return getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#ff450a';
	}
	function muted(): string {
		return getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() || '#888';
	}

	function render() {
		if (chart) chart.destroy();
		chart = new Chart(canvas, {
			type: 'bar',
			data: {
				labels,
				datasets: [{ label, data: values, backgroundColor: accent(), borderRadius: 2 }]
			},
			options: {
				responsive: true,
				maintainAspectRatio: false,
				plugins: { legend: { display: false } },
				scales: {
					x: { ticks: { color: muted() }, grid: { display: false } },
					y: { ticks: { color: muted() }, grid: { color: 'rgba(128,128,128,0.15)' }, beginAtZero: true, max }
				}
			}
		});
	}

	onMount(render);
	$effect(() => {
		labels;
		values;
		if (chart) render();
	});
	onDestroy(() => chart?.destroy());
</script>

<div class="h-64">
	<canvas bind:this={canvas}></canvas>
</div>
