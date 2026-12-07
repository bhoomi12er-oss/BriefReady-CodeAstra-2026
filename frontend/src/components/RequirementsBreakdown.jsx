import { CheckCircle2, AlertTriangle, HelpCircle, Quote } from 'lucide-react';

export function RequirementsBreakdown({
  confirmed,
  unclear,
  missing,
  activeHighlight,
  onSelectHighlight,
}) {
  return (
    <section aria-label="Requirement analysis breakdown" className="grid gap-5 lg:grid-cols-3">
      {/* A. Confirmed Requirements */}
      <div className="flex flex-col rounded-2xl border border-emerald-200/90 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-emerald-100 bg-emerald-50/60 px-4 py-3 rounded-t-2xl">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
            <h3 className="text-sm font-semibold text-emerald-950">Confirmed Requirements</h3>
          </div>
          <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-xs font-semibold text-emerald-800">
            {confirmed.length}
          </span>
        </div>

        <div className="flex-1 space-y-3 p-4">
          {confirmed.length === 0 ? (
            <p className="rounded-xl border border-dashed border-slate-200 p-4 text-xs text-slate-500">
              No explicit, unambiguous requirements were confirmed in the request.
            </p>
          ) : (
            confirmed.map((item) => {
              const isHighlighted =
                activeHighlight?.type === 'confirmed' &&
                activeHighlight?.phrase === item.source_phrase;
              return (
                <div
                  key={item.id}
                  onMouseEnter={() =>
                    onSelectHighlight({ type: 'confirmed', phrase: item.source_phrase })
                  }
                  onMouseLeave={() => onSelectHighlight(null)}
                  onClick={() =>
                    onSelectHighlight({ type: 'confirmed', phrase: item.source_phrase })
                  }
                  className={`cursor-pointer rounded-xl border p-3.5 transition ${
                    isHighlighted
                      ? 'border-emerald-400 bg-emerald-50/60 shadow-sm'
                      : 'border-slate-200 bg-slate-50/40 hover:border-emerald-300 hover:bg-emerald-50/30'
                  }`}
                >
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="rounded bg-emerald-100 px-2 py-0.5 text-[11px] font-semibold text-emerald-800">
                      {item.category}
                    </span>
                    <span className="font-mono text-[10px] text-slate-400">{item.id}</span>
                  </div>
                  <p className="text-sm font-medium text-navy-900">{item.requirement}</p>
                  <div className="mt-2.5 flex items-start gap-1.5 rounded-lg border border-emerald-200/80 bg-white px-2.5 py-1.5 text-xs text-emerald-900">
                    <Quote className="mt-0.5 h-3 w-3 shrink-0 text-emerald-600" />
                    <span className="font-mono text-[11px] leading-snug">
                      &ldquo;{item.source_phrase}&rdquo;
                    </span>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>

      {/* B. Unclear Requirements */}
      <div className="flex flex-col rounded-2xl border border-amber-200/90 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-amber-100 bg-amber-50/60 px-4 py-3 rounded-t-2xl">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-4 w-4 text-amber-600" />
            <h3 className="text-sm font-semibold text-amber-950">Unclear / Ambiguous</h3>
          </div>
          <span className="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">
            {unclear.length}
          </span>
        </div>

        <div className="flex-1 space-y-3 p-4">
          {unclear.length === 0 ? (
            <p className="rounded-xl border border-dashed border-slate-200 p-4 text-xs text-slate-500">
              No subjective or ambiguous phrasing detected.
            </p>
          ) : (
            unclear.map((item) => {
              const isHighlighted =
                activeHighlight?.type === 'unclear' &&
                activeHighlight?.phrase === item.source_phrase;
              return (
                <div
                  key={item.id}
                  onMouseEnter={() =>
                    onSelectHighlight({ type: 'unclear', phrase: item.source_phrase })
                  }
                  onMouseLeave={() => onSelectHighlight(null)}
                  onClick={() =>
                    onSelectHighlight({ type: 'unclear', phrase: item.source_phrase })
                  }
                  className={`cursor-pointer rounded-xl border p-3.5 transition ${
                    isHighlighted
                      ? 'border-amber-400 bg-amber-50/70 shadow-sm'
                      : 'border-slate-200 bg-slate-50/40 hover:border-amber-300 hover:bg-amber-50/30'
                  }`}
                >
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="rounded bg-amber-100 px-2 py-0.5 text-[11px] font-semibold text-amber-900">
                      {item.ambiguity_type}
                    </span>
                    <span className="font-mono text-[10px] text-slate-400">{item.id}</span>
                  </div>
                  <p className="text-sm font-medium text-navy-900">{item.term_or_requirement}</p>
                  <div className="mt-2 flex items-start gap-1.5 rounded-lg border border-amber-200/80 bg-white px-2.5 py-1.5 text-xs text-amber-950">
                    <Quote className="mt-0.5 h-3 w-3 shrink-0 text-amber-600" />
                    <span className="font-mono text-[11px] leading-snug">
                      &ldquo;{item.source_phrase}&rdquo;
                    </span>
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-slate-600">
                    <span className="font-semibold text-slate-700">Why clarify: </span>
                    {item.clarification_needed}
                  </p>
                </div>
              );
            })
          )}
        </div>
      </div>

      {/* C. Missing Information */}
      <div className="flex flex-col rounded-2xl border border-rose-200/90 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-rose-100 bg-rose-50/60 px-4 py-3 rounded-t-2xl">
          <div className="flex items-center gap-2">
            <HelpCircle className="h-4 w-4 text-rose-600" />
            <h3 className="text-sm font-semibold text-rose-950">Missing Information</h3>
          </div>
          <span className="rounded-full bg-rose-100 px-2 py-0.5 text-xs font-semibold text-rose-800">
            {missing.length}
          </span>
        </div>

        <div className="flex-1 space-y-3 p-4">
          {missing.length === 0 ? (
            <p className="rounded-xl border border-dashed border-slate-200 p-4 text-xs text-slate-500">
              All core project decisions were addressed in the request.
            </p>
          ) : (
            missing.map((item) => (
              <div
                key={item.id}
                className="rounded-xl border border-slate-200 bg-slate-50/40 p-3.5"
              >
                <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2">
                  <span className="rounded bg-rose-100 px-2 py-0.5 text-[11px] font-semibold text-rose-800">
                    {item.impact_area} Impact
                  </span>
                  <span className="rounded-full border border-slate-200 bg-white px-2 py-0.5 text-[10px] font-semibold text-slate-600">
                    {item.status || 'To be confirmed'}
                  </span>
                </div>
                <p className="text-sm font-medium text-navy-900">{item.topic}</p>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{item.description}</p>
              </div>
            ))
          )}
        </div>
      </div>
    </section>
  );
}

