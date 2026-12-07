import { useMemo } from 'react';
import { FileText, Quote } from 'lucide-react';

/**
 * Displays the exact preserved original request and highlights the active
 * evidence phrase (or all confirmed/unclear evidence phrases) for traceability.
 */
export function OriginalRequestViewer({ originalRequest, activeHighlight }) {
  const renderedSegments = useMemo(() => {
    if (!activeHighlight?.phrase) {
      return [{ text: originalRequest, type: 'plain' }];
    }

    const phrase = activeHighlight.phrase;
    const idx = originalRequest.indexOf(phrase);
    if (idx === -1) {
      return [{ text: originalRequest, type: 'plain' }];
    }

    const segments = [];
    if (idx > 0) {
      segments.push({ text: originalRequest.slice(0, idx), type: 'plain' });
    }
    segments.push({ text: phrase, type: activeHighlight.type });
    if (idx + phrase.length < originalRequest.length) {
      segments.push({ text: originalRequest.slice(idx + phrase.length), type: 'plain' });
    }
    return segments;
  }, [originalRequest, activeHighlight]);

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-navy-50 p-1.5 text-navy-700">
            <FileText className="h-4 w-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-navy-900">
              Preserved Original Request (Evidence Source)
            </h3>
            <p className="text-xs text-slate-500">
              Hover or click any Confirmed or Unclear card below to highlight its exact quote here.
            </p>
          </div>
        </div>
        {activeHighlight?.phrase && (
          <span
            className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium ${
              activeHighlight.type === 'confirmed'
                ? 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200'
                : 'bg-amber-50 text-amber-800 ring-1 ring-amber-200'
            }`}
          >
            <Quote className="h-3 w-3" />
            Highlighting {activeHighlight.type === 'confirmed' ? 'Confirmed' : 'Unclear'} quote
          </span>
        )}
      </div>

      <div className="rounded-xl border border-slate-200/80 bg-slate-50/80 p-4 font-mono text-xs leading-relaxed text-slate-800 whitespace-pre-wrap sm:text-[13px]">
        {renderedSegments.map((seg, index) => {
          if (seg.type === 'confirmed') {
            return (
              <mark
                key={index}
                className="rounded bg-emerald-200/80 px-1 py-0.5 font-semibold text-emerald-950 ring-1 ring-emerald-400"
              >
                {seg.text}
              </mark>
            );
          }
          if (seg.type === 'unclear') {
            return (
              <mark
                key={index}
                className="rounded bg-amber-200/80 px-1 py-0.5 font-semibold text-amber-950 ring-1 ring-amber-400"
              >
                {seg.text}
              </mark>
            );
          }
          return <span key={index}>{seg.text}</span>;
        })}
      </div>
    </section>
  );
}

