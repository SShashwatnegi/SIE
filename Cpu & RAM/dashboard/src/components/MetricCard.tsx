import React from 'react';

interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  subtitle?: string;
  gradient: string;
  icon?: string;
}

export function MetricCard({ title, value, unit, subtitle, gradient, icon }: MetricCardProps) {
  return (
    <div
      className="metric-card"
      style={{
        background: `linear-gradient(135deg, ${gradient})`,
        boxShadow: `0 8px 32px ${gradient.split(',')[0]}40`,
      }}
    >
      <div className="metric-card-header">
        {icon && <span className="metric-icon">{icon}</span>}
        <span className="metric-title">{title}</span>
      </div>
      <div className="metric-value">
        {value}
        {unit && <span className="metric-unit">{unit}</span>}
      </div>
      {subtitle && <div className="metric-subtitle">{subtitle}</div>}
    </div>
  );
}
