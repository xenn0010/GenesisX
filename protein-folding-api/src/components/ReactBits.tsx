import React from "react";

export const GradientBadge: React.FC<{ label: string }> = ({ label }) => (
  <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/70 text-slate-800 text-xs font-medium shadow-sm">
    <span className="inline-block w-1.5 h-1.5 rounded-full bg-teal-500" />
    {label}
  </span>
);

export const StatCard: React.FC<{ title: string; value: string; hint?: string }>
  = ({ title, value, hint }) => (
  <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm">
    <div className="text-[13px] text-slate-500">{title}</div>
    <div className="mt-1 text-2xl font-semibold text-slate-900">{value}</div>
    {hint && <div className="text-xs text-slate-400 mt-1">{hint}</div>}
  </div>
);

export const FeatureCard: React.FC<{ title: string; desc: string; icon?: React.ReactNode }>
  = ({ title, desc, icon }) => (
  <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm hover:shadow-md transition-shadow">
    <div className="flex items-center gap-3">
      <div className="w-10 h-10 rounded-lg brand-gradient grid place-items-center text-white">
        {icon ?? <span className="text-lg">★</span>}
      </div>
      <div className="font-medium text-slate-900">{title}</div>
    </div>
    <p className="text-sm text-slate-600 mt-3 leading-relaxed">{desc}</p>
  </div>
);

export const StepsTimeline: React.FC<{ steps: Array<{ label: string; desc: string }> }>
  = ({ steps }) => (
  <ol className="relative border-s border-slate-200 pl-5">
    {steps.map((s, i) => (
      <li key={i} className="mb-6">
        <div className="absolute -left-2 top-1 w-3 h-3 rounded-full bg-teal-500" />
        <div className="text-sm font-medium text-slate-900">{s.label}</div>
        <div className="text-sm text-slate-600">{s.desc}</div>
      </li>
    ))}
  </ol>
);

export const FooterCTA: React.FC<{ title: string; subtitle: string; action: { label: string; href: string } }>
  = ({ title, subtitle, action }) => (
  <div className="brand-gradient rounded-2xl p-6 sm:p-10 text-white glow">
    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div className="text-xl sm:text-2xl font-semibold">{title}</div>
        <div className="text-white/80 text-sm sm:text-base">{subtitle}</div>
      </div>
      <a href={action.href} className="inline-flex items-center px-4 py-2 bg-white text-slate-900 rounded-lg text-sm font-medium hover:bg-white/90">
        {action.label}
      </a>
    </div>
  </div>
);

