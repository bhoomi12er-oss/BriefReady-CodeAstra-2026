import { useState } from 'react';
import { Check, Copy, MessageSquareWarning } from 'lucide-react';
import { copyTextToClipboard } from '../utils/clipboard';

const PRIORITY_STYLES = {
  'P1 - Critical': 'bg-rose-100 text-rose-800 ring-rose-200',
  'P2 - High': 'bg-amber-100 text-amber-800 ring-amber-200',
  'P3 - Medium': 'bg-slate-100 text-slate-700 ring-slate-200',
};

export function ClientQuestionsPanel({ questions, onCopySuccess }) {
  const [copiedId, setCopiedId] = useState(null);

  const handleCopyOne = async (q) => {
    const text = `[${q.priority}] ${q.question}\nWhy it matters: ${q.why_it_matters}`;
    const ok = await copyTextToClipboard(text);
    if (ok) {
      setCopiedId(q.id);
      onCopySuccess?.('Question copied to clipboard');
      setTimeout(() => setCopiedId(null), 1800);
    }
  };

  const handleCopyAll = async () => {
    const text = questions
      .map(
        (q, idx) =>
          `${idx + 1}. [${q.priority}] (${q.impact_areas.join(', ')}) ${q.question}\n   Why this matters: ${q.why_it_matters}`
      )
      .join('\n\n');
    const ok = await copyTextToClipboard(text);
    if (ok) {
      setCopiedId('ALL');
      onCopySuccess?.('All prioritised client questions copied');
      setTimeout(() => setCopiedId(null), 2000);
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-navy-50 p-1.5 text-navy-800">
            <MessageSquareWarning className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-navy-900">Prioritised Client Questions</h3>
            <p className="text-xs text-slate-500">
              Ranked by likely impact on scope, cost, schedule, and delivery.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleCopyAll}
          disabled={questions.length === 0}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
        >
          {copiedId === 'ALL' ? (
            <>
              <Check className="h-3.5 w-3.5 text-emerald-600" />
              <span className="text-emerald-700">Copied All</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" />
              <span>Copy All Questions</span>
            </>
          )}
        </button>
      </div>

      {questions.length === 0 ? (
        <p className="rounded-xl border border-dashed border-slate-200 p-4 text-xs text-slate-500">
          No open client questions needed — all major requirements are defined.
        </p>
      ) : (
        <div className="space-y-3">
          {questions.map((q) => (
            <div
              key={q.id}
              className="rounded-xl border border-slate-200 bg-slate-50/40 p-3.5 transition hover:border-slate-300 hover:bg-white"
            >
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ${
                      PRIORITY_STYLES[q.priority] || PRIORITY_STYLES['P2 - High']
                    }`}
                  >
                    {q.priority}
                  </span>
                  {q.impact_areas.map((area) => (
                    <span
                      key={area}
                      className="rounded bg-brand-50 px-2 py-0.5 text-[11px] font-medium text-brand-700"
                    >
                      {area}
                    </span>
                  ))}
                </div>

                <button
                  type="button"
                  onClick={() => handleCopyOne(q)}
                  className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] font-medium text-slate-500 transition hover:bg-slate-100 hover:text-navy-900"
                  aria-label={`Copy question ${q.id}`}
                >
                  {copiedId === q.id ? (
                    <>
                      <Check className="h-3 w-3 text-emerald-600" />
                      <span className="text-emerald-700">Copied</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-3 w-3" />
                      <span>Copy</span>
                    </>
                  )}
                </button>
              </div>

              <p className="text-sm font-medium text-navy-900">{q.question}</p>
              <p className="mt-2 rounded-lg bg-slate-100/80 px-2.5 py-1.5 text-xs text-slate-600">
                <span className="font-semibold text-navy-800">Why it matters: </span>
                {q.why_it_matters}
              </p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

