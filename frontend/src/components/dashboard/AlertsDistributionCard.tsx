
'use client';

import React from 'react';
import { AlertTriangle, ShieldAlert, AlertCircle, Info } from 'lucide-react';

interface AlertsDistributionCardProps {
  critical: number;
  high: number;
  medium: number;
  low: number;
}

export function AlertsDistributionCard({
  critical,
  high,
  medium,
  low,
}: AlertsDistributionCardProps) {
  const alerts = [
    {
      label: 'Critical',
      count: critical,
      color: '#F87171',
      icon: ShieldAlert,
    },
    {
      label: 'High',
      count: high,
      color: '#FBBF24',
      icon: AlertTriangle,
    },
    {
      label: 'Medium',
      count: medium,
      color: '#60A5FA',
      icon: AlertCircle,
    },
    {
      label: 'Low',
      count: low,
      color: '#34D399',
      icon: Info,
    },
  ];

  const total = alerts.reduce((sum, alert) => sum + Math.max(0, alert.count), 0);

  return (
    <section className="rounded-2xl border border-white/[0.08] bg-[#11161E] p-6 shadow-lg">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-white">
            Alerts Distribution
          </h2>
          <p className="mt-1 text-xs text-[#94A3B8]">
            Security alerts grouped by severity
          </p>
        </div>
        <div className="rounded-lg bg-[#F87171]/10 p-2">
          <ShieldAlert className="h-5 w-5 text-[#F87171]" />
        </div>
      </div>

      <div className="mb-5">
        <p className="text-3xl font-bold text-white">{total}</p>
        <p className="text-xs text-[#94A3B8]">Total alerts</p>
      </div>

      <div className="space-y-4">
        {alerts.map((alert) => {
          const Icon = alert.icon;
          const safeCount = Math.max(0, alert.count);
          const percentage = total > 0 ? (safeCount / total) * 100 : 0;

          return (
            <div key={alert.label}>
              <div className="mb-2 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Icon className="h-4 w-4" style={{ color: alert.color }} />
                  <span className="text-sm text-[#CBD5E1]">{alert.label}</span>
                </div>
                <span className="text-sm font-semibold text-white">
                  {safeCount}
                </span>
              </div>

              <div className="h-2 overflow-hidden rounded-full bg-white/[0.06]">
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{
                    width: `${percentage}%`,
                    backgroundColor: alert.color,
                  }}
                />
              </div>

              <p className="mt-1 text-right text-[10px] text-[#64748B]">
                {percentage.toFixed(1)}%
              </p>
            </div>
          );
        })}
      </div>

      {total === 0 && (
        <p className="mt-4 text-center text-xs text-[#94A3B8]">
          No alerts currently recorded.
        </p>
      )}
    </section>
  );
}
