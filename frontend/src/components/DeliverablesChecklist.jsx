import { useState } from 'react';
import { Check, CheckSquare, Copy, ListChecks, Quote, Square } from 'lucide-react';
import { copyTextToClipboard } from '../utils/clipboard';

export function DeliverablesChecklist({ deliverables, onToggleDeliverable, onCopySuccess }) {
  const [copied, setCopied] = useState(false);

  const completedCount = deliverables.filter((d) => d.completed).length;
  const progress =
    deliverables.length > 0 ? Math.round((completedCount / deliverables.length) * 100) : 0;

  const handleCopyChecklist = async () => {
    const markdown = deliverables
      .map(
        (d) =>
          `- [${d.completed ? 'x' : ' '}] **${d.title}** — ${d.description} (Evidence: "${d.source_evidence}")`
      )
      .join('\n');
    const ok = await copyTextToClipboard(markdown);
    if (ok) {
      setCopied(true);
      onCopySuccess?.('Deliverables checklist copied to clipboard');
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-brand-50 p-1.5 text-brand-700">
            <ListChecks className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-navy-900">Deliverables Checklist</h3>
            <p className="text-xs text-slate-500">
              Grounded strictly in confirmed request statements. Mark items complete as you scope
              or build.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleCopyChecklist}
          disabled={deliverables.length === 0}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
        >
          {copied ? (
            <>
              <Check className="h-3.5 w-3.5 text-emerald-600" />
              <span className="text-emerald-700">Copied</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" />
              <span>Copy Checklist</span>
            </>
          )}
        </button>
      </div>

      {/* Progress Bar */}
      <div className="mb-4">
        <div className="mb-1.5 flex items-center justify-between text-xs">
          <span className="font-medium text-slate-600">
            {completedCount} of {deliverables.length} deliverables completed
          </span>
          <span className="font-semibold text-brand-700">{progress}%</span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-brand-600 transition-all duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      <div className="space-y-2.5">
        {deliverables.map((item) => (
          <label
            key={item.id}
            className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3.5 transition ${
              item.completed
                ? 'border-emerald-200 bg-emerald-50/40'
                : 'border-slate-200 bg-slate-50/40 hover:border-brand-300 hover:bg-white'
            }`}
          >
            <input
              type="checkbox"
              checked={item.completed}
              onChange={() => onToggleDeliverable(item.id)}
              className="sr-only"
            />
            <span className="mt-0.5 shrink-0 text-brand-700">
              {item.completed ? (
                <CheckSquare className="h-4 w-4 text-emerald-600" />
              ) : (
                <Square className="h-4 w-4 text-slate-400" />
              )}
            </span>
            <div className="min-w-0 flex-1">
              <p
                className={`text-sm font-medium ${
                  item.completed ? 'text-slate-500 line-through' : 'text-navy-900'
                }`}
              >
                {item.title}
              </p>
              <p className="mt-0.5 text-xs text-slate-600">{item.description}</p>
              <div className="mt-2 inline-flex items-center gap-1 rounded-md bg-white px-2 py-0.5 text-[11px] text-slate-600 ring-1 ring-slate-200">
                <Quote className="h-3 w-3 text-brand-600" />
                <span className="font-mono">Source: &ldquo;{item.source_evidence}&rdquo;</span>
              </div>
            </div>
          </label>
        ))}
      </div>
    </section>
  );
}

