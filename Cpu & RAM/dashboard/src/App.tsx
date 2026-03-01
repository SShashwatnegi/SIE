import { useMetrics } from './hooks/useMetrics';
import { MetricCard } from './components/MetricCard';
import { LineChart } from './components/LineChart';
import type { Metrics } from './types';

const GRADIENTS = {
  cyan: 'rgba(34,211,238,0.15), rgba(6,182,212,0.05)',
  emerald: 'rgba(52,211,153,0.15), rgba(16,185,129,0.05)',
  violet: 'rgba(167,139,250,0.15), rgba(139,92,246,0.05)',
  amber: 'rgba(251,191,36,0.15), rgba(245,158,11,0.05)',
  rose: 'rgba(251,113,133,0.15), rgba(244,63,94,0.05)',
  blue: 'rgba(96,165,250,0.15), rgba(59,130,246,0.05)',
};

const COLORS = {
  cyan: '#22d3ee',
  emerald: '#34d399',
  violet: '#a78bfa',
  amber: '#fbbf24',
  rose: '#fb7185',
  blue: '#60a5fa',
};

function formatChartData(history: Metrics[], key: keyof Metrics): { time: string; value: number }[] {
  return history
    .map((m) => {
      const v = m[key];
      const num = typeof v === 'number' ? v : (v != null ? parseFloat(String(v)) : null);
      return num != null && !Number.isNaN(num) ? { time: m.timestamp, value: num } : null;
    })
    .filter((x): x is { time: string; value: number } => x != null);
}

function App() {
  const { current, history, probe, error } = useMetrics(1000);

  const cpuData = formatChartData(history, 'cpu_usage');
  const ramData = formatChartData(history, 'ram_usage');
  const tempData = formatChartData(history, 'cpu_temp');
  const powerData = formatChartData(history, 'cpu_power');
  const threadData = formatChartData(history, 'thread_count');
  const freqData = formatChartData(history, 'pcore_avg_freq');

  return (
    <div className="app">
      <div className="bg-gradient" />
      <header className="header">
        <div className="logo">
          <span className="logo-icon">◈</span>
          <h1>SIE System Monitor</h1>
        </div>
        <div className="header-meta">
          {probe && (
            <span className="platform">
              {probe.cpu?.cpu_brand || 'CPU'} · {probe.memory?.total_ram_gb} GB RAM
            </span>
          )}
          {current && (
            <span className={`status ${error ? 'error' : 'live'}`}>
              {error ? '● Offline' : '● Live'}
            </span>
          )}
        </div>
      </header>

      {error && (
        <div className="banner error">
          Cannot connect to API. Start the backend: <code>uvicorn api.server:app --reload</code>
        </div>
      )}

      <main className="main">
        <section className="cards">
          <MetricCard
            title="CPU Usage"
            value={current?.cpu_usage ?? '—'}
            unit="%"
            gradient={GRADIENTS.cyan}
            icon="⚡"
          />
          <MetricCard
            title="RAM Usage"
            value={current?.ram_usage ?? '—'}
            unit="%"
            gradient={GRADIENTS.emerald}
            icon="▣"
          />
          <MetricCard
            title="CPU Temperature"
            value={current?.cpu_temp ?? '—'}
            unit="°C"
            gradient={GRADIENTS.rose}
            icon="🌡"
          />
          <MetricCard
            title="Power"
            value={current?.cpu_power ?? '—'}
            unit="W"
            gradient={GRADIENTS.amber}
            icon="⚡"
          />
          <MetricCard
            title="Thread Count"
            value={current?.thread_count ?? '—'}
            subtitle={current?.phase || 'idle'}
            gradient={GRADIENTS.violet}
            icon="⎔"
          />
          <MetricCard
            title="P-Core Freq"
            value={current?.pcore_avg_freq ?? '—'}
            unit="MHz"
            gradient={GRADIENTS.blue}
            icon="ƒ"
          />
        </section>

        <section className="charts">
          <div className="chart-card">
            <LineChart
              data={cpuData}
              color={COLORS.cyan}
              unit="%"
              title="CPU Usage"
              gradientId="grad-cpu"
            />
          </div>
          <div className="chart-card">
            <LineChart
              data={ramData}
              color={COLORS.emerald}
              unit="%"
              title="RAM Usage"
              gradientId="grad-ram"
            />
          </div>
          <div className="chart-card">
            <LineChart
              data={tempData}
              color={COLORS.rose}
              unit="°C"
              title="CPU Temperature"
              gradientId="grad-temp"
            />
          </div>
          <div className="chart-card">
            <LineChart
              data={powerData}
              color={COLORS.amber}
              unit="W"
              title="Power Usage"
              gradientId="grad-power"
            />
          </div>
          <div className="chart-card">
            <LineChart
              data={threadData}
              color={COLORS.violet}
              title="Thread Count"
              gradientId="grad-threads"
            />
          </div>
          <div className="chart-card">
            <LineChart
              data={freqData}
              color={COLORS.blue}
              unit="MHz"
              title="P-Core Frequency"
              gradientId="grad-freq"
            />
          </div>
        </section>

        {probe && (
          <section className="probe-section">
            <h2>System Info</h2>
            <div className="probe-grid">
              <div className="probe-item">
                <span className="probe-label">Safe Threads</span>
                <span className="probe-value">{probe.safe_operating_envelope?.safe_threads ?? '—'}</span>
              </div>
              <div className="probe-item">
                <span className="probe-label">Memory Stress Limit</span>
                <span className="probe-value">{probe.safe_operating_envelope?.memory_stress_gb ?? '—'} GB</span>
              </div>
              <div className="probe-item">
                <span className="probe-label">Logical Cores</span>
                <span className="probe-value">{probe.cpu?.cores_logical ?? '—'}</span>
              </div>
              <div className="probe-item">
                <span className="probe-label">Physical Cores</span>
                <span className="probe-value">{probe.cpu?.cores_physical ?? '—'}</span>
              </div>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
