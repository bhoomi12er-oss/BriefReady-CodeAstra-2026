import { useState } from 'react';
import { Check, Copy, FileEdit, RotateCcw } from 'lucide-react';
import { copyTextToClipboard } from '../utils/clipboard';

const BRIEF_SECTIONS = [
  {
    key: 'project_overview',
    title: 'Project Overview',
    rows: 5,
    hint: 'Summary, target audience, timeline, and budget (unresolved fields labelled "To be confirmed").',
  },
  {
    key: 'confirmed_requirements',
    title: 'Confirmed Requirements',
    rows: 5,
    hint: 'Explicitly stated items backed by direct quotes from the client request.',
  },
  {
    key: 'unclear_requirements',
    title: 'Unclear Requirements',
    rows: 5,
    hint: 'Subjective or ambiguous wording requiring stakeholder alignment.',
  },
  {
    key: 'missing_decisions',
    title: 'Missing Decisions',
    rows: 5,
    hint: 'Unanswered decisions marked "To be confirmed" before final estimation.',
  },
  {
    key: 'scope_and_deliverables',
    title: 'Scope and Deliverables',
    rows: 5,
    hint: 'Actionable deliverables strictly supported by confirmed requirements.',
  },
  {
    key: 'open_questions',
    title: 'Open Questions',
    rows: 5,
    hint: 'Prioritised questions to share with the client or team.',
  },
];

export function ProjectBriefEditor({
  brief,
  originalRequest,
  projectTitle,
  onUpdateSection,
  onResetBrief,
  isEdited,
  onCopySuccess,
}) {
  const [copiedKey, setCopiedKey] = useState(null);

  const handleCopySection = async (section) => {
    const content = `## ${section.title}\n${brief[section.key] || ''}`;
    const ok = await copyTextToClipboard(content);
    if (ok) {
      setCopiedKey(section.key);
      onCopySuccess?.(`${section.title} copied to clipboard`);
      setTimeout(() => setCopiedKey(null), 2000);
    }
  };

  const handleCopyFullBrief = async () => {
    const sectionsMarkdown = BRIEF_SECTIONS.map(
      (sec) => `## ${sec.title}\n${brief[sec.key] || 'To be confirmed'}`
    ).join('\n\n');

    const fullMarkdown = [
      `# ${projectTitle || 'Project Brief'}`,
      sectionsMarkdown,
      `## Original Request (Preserved)\n> ${originalRequest.replace(/\n/g, '\n> ')}`,
    ].join('\n\n');

    const ok = await copyTextToClipboard(fullMarkdown);
    if (ok) {
      setCopiedKey('FULL_BRIEF');
      onCopySuccess?.('Full project brief copied to clipboard');
      setTimeout(() => setCopiedKey(null), 2200);
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-xl bg-navy-900 p-2 text-white">
            <FileEdit className="h-4 w-4 text-brand-400" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-semibold text-navy-900">
                Editable Project Brief
              </h3>
              {isEdited && (
                <span className="rounded-full bg-brand-50 px-2 py-0.5 text-[11px] font-semibold text-brand-700 ring-1 ring-brand-200">
                  Edited
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500">
              Edit any section inline before sharing. All unresolved fields remain marked &ldquo;To
              be confirmed&rdquo;.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {isEdited && (
            <button
              type="button"
              onClick={onResetBrief}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50 hover:text-navy-900"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Reset Edits</span>
            </button>
          )}
          <button
            type="button"
            onClick={handleCopyFullBrief}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-navy-800 focus:outline-none focus:ring-2 focus:ring-brand-500 focus:ring-offset-1"
          >
            {copiedKey === 'FULL_BRIEF' ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-400" />
                <span>Copied Full Brief!</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copy Full Brief</span>
              </>
            )}
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {BRIEF_SECTIONS.map((section) => {
          const value = brief[section.key] || '';
          const hasTbc = value.toLowerCase().includes('to be confirmed');
          const isSectionCopied = copiedKey === section.key;

          return (
            <div
              key={section.key}
              className="flex flex-col rounded-xl border border-slate-200 bg-slate-50/50 p-4 transition focus-within:border-brand-400 focus-within:bg-white"
            >
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <label
                    htmlFor={`brief-${section.key}`}
                    className="text-sm font-semibold text-navy-900"
                  >
                    {section.title}
                  </label>
                  {hasTbc && (
                    <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                      Contains TBC
                    </span>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => handleCopySection(section)}
                  aria-label={`Copy ${section.title}`}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-medium text-slate-700 transition hover:bg-slate-50"
                >
                  {isSectionCopied ? (
                    <>
                      <Check className="h-3 w-3 text-emerald-600" />
                      <span className="text-emerald-700">Copied!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-3 w-3" />
                      <span>Copy</span>
                    </>
                  )}
                </button>
              </div>

              <p className="mb-2 text-[11px] text-slate-500">{section.hint}</p>

              <textarea
                id={`brief-${section.key}`}
                rows={section.rows}
                value={value}
                onChange={(e) => onUpdateSection(section.key, e.target.value)}
                className="w-full flex-1 resize-y rounded-lg border border-slate-200 bg-white p-3 font-mono text-xs leading-relaxed text-slate-800 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
              />
            </div>
          );
        })}
      </div>
    </section>
  );
}

