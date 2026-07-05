import Link from "next/link";

export function StatCard({
  label,
  value,
  subtext,
  href
}: {
  label: string;
  value: string | number;
  subtext?: string;
  href?: string;
}) {
  const card = (
    <div className="flex min-h-[152px] flex-col rounded-[2rem] border border-slate-200 bg-white p-6 shadow-[0_18px_60px_rgba(15,23,42,0.06)] backdrop-blur transition hover:-translate-y-0.5 hover:border-slate-400 hover:bg-slate-50">
      <p className="text-xs uppercase tracking-[0.32em] text-slate-500">{label}</p>
      <p className="mt-3 text-4xl font-semibold tracking-[-0.03em] text-slate-950">{value}</p>
      {subtext ? <p className="mt-auto pt-4 text-sm text-slate-500">{subtext}</p> : null}
    </div>
  );

  return href ? (
    <Link href={href} className="block cursor-pointer">
      {card}
    </Link>
  ) : (
    card
  );
}
