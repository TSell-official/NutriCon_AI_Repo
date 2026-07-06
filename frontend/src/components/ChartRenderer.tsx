import { useEffect, useState } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar, Line, Pie, Doughnut } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

interface ChartData {
  type: 'bar' | 'line' | 'pie' | 'doughnut';
  data: {
    labels: string[];
    datasets: {
      label: string;
      data: number[];
      backgroundColor?: string | string[];
      borderColor?: string | string[];
    }[];
  };
}

export function ChartRenderer({ jsonString }: { jsonString: string }) {
  const [chartData, setChartData] = useState<ChartData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    try {
      const parsed = JSON.parse(jsonString) as ChartData;
      
      // Inject theme colors if they aren't provided by the AI
      const defaultColors = [
        'rgba(249, 115, 22, 0.8)', // orange-500
        'rgba(251, 146, 60, 0.8)', // orange-400
        'rgba(253, 186, 116, 0.8)', // orange-300
        'rgba(255, 237, 213, 0.8)', // orange-100
        'rgba(255, 255, 255, 0.8)', // white
      ];

      parsed.data.datasets = parsed.data.datasets.map((dataset) => ({
        ...dataset,
        backgroundColor: dataset.backgroundColor || (parsed.type === 'pie' || parsed.type === 'doughnut' ? defaultColors : defaultColors[0]),
        borderColor: dataset.borderColor || (parsed.type === 'pie' || parsed.type === 'doughnut' ? defaultColors : defaultColors[0]),
        borderWidth: 1,
      }));

      setChartData(parsed);
    } catch (e) {
      setError("Failed to parse chart data");
      console.error("Chart parse error:", e);
    }
  }, [jsonString]);

  if (error) return <div className="text-red-500 bg-red-500/10 p-4 rounded-lg text-sm">{error}</div>;
  if (!chartData) return <div className="animate-pulse bg-white/5 rounded-lg h-64 w-full"></div>;

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: {
          color: 'rgba(255,255,255,0.7)',
          font: {
            family: 'Inter, sans-serif'
          }
        }
      },
    },
    scales: chartData.type !== 'pie' && chartData.type !== 'doughnut' ? {
      y: {
        grid: { color: 'rgba(255,255,255,0.1)' },
        ticks: { color: 'rgba(255,255,255,0.5)' }
      },
      x: {
        grid: { color: 'rgba(255,255,255,0.1)' },
        ticks: { color: 'rgba(255,255,255,0.5)' }
      }
    } : undefined
  };

  return (
    <div className="w-full h-72 bg-white/5 border border-white/10 p-4 rounded-xl my-4">
      {chartData.type === 'bar' && <Bar options={options} data={chartData.data} />}
      {chartData.type === 'line' && <Line options={options} data={chartData.data} />}
      {chartData.type === 'pie' && <Pie options={options} data={chartData.data} />}
      {chartData.type === 'doughnut' && <Doughnut options={options} data={chartData.data} />}
    </div>
  );
}
