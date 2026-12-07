import { CheckCircle2, AlertTriangle, HelpCircle, ListChecks } from 'lucide-react';

export function SummaryStatsBar({ data, completedDeliverablesCount }) {
  const stats = [
    {
      label: 'Confirmed Facts',
      value: data.confirmed.length,
      sub: 'Backed by exact quotes',
      icon: CheckCircle2,
      tone: 'border-emerald-200 bg-emerald-50/50 text-emerald-700',
    },
    {
      label: 'Unclear Terms',
      value: data.unclear.length,
      sub: 'Ambiguous wording flagged',
      icon: AlertTriangle,
      tone: 'border-amber-200 bg-amber-50/50 text-amber-700',
    },
    {
      label: 'Missing Decisions',
      value: data.missing.length,
      sub: 'Marked "To be confirmed"',
      icon: HelpCircle,
      tone: 'border-rose-200 bg-rose-50/50 text-rose-700',
    },
    {
      label: 'Deliverables Ready',
      value: `${completedDeliverablesCount}/${data.deliverables.length}`,
      sub: `${data.client_questions.length} client questions`,
      icon: ListChecks,
      tone: 'border-brand-200 bg-brand-50/50 text-brand-700',
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      {stats.map((stat) => {
        const Icon = stat.icon;
        return (
          <div
            key={stat.label}
            className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-slate-300"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500">{stat.label}</span>
              <div className={`rounded-lg border p-1.5 ${stat.tone}`}>
                <Icon className="h-4 w-4" />
              </div>
            </div>
            <div className="mt-2 text-2xl font-bold tracking-tight text-navy-900">{stat.value}</div>
            <p className="mt-0.5 text-xs text-slate-500">{stat.sub}</p>
          </div>
        );
      })}
    </div>
  );
}

