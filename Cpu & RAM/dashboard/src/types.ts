export interface Metrics {
  timestamp: string;
  cpu_usage: number;
  ram_usage: number;
  thread_count: number;
  phase: string;
  cpu_temp: number | null;
  cpu_power: number | null;
  pcore_avg_freq: number | null;
  pcore_freq_std: number | null;
}

export interface SystemProbe {
  timestamp: string;
  platform: string;
  cpu: {
    cores_logical: number;
    cores_physical: number;
    max_freq: number | null;
    current_freq: number | null;
    cpu_brand: string | null;
  };
  memory: {
    total_ram_gb: number;
    available_ram_gb: number;
    used_ram_percent: number;
  };
  temperature_available: boolean;
  initial_temperature: number | null;
  safe_operating_envelope: {
    safe_threads: number;
    memory_stress_gb: number;
    temperature_available: boolean;
  };
}
