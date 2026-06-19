import { NavLink } from 'react-router-dom';

const navItems = [
  { to: '/live', label: 'Canlı Tarama', end: false },
  { to: '/expected-loads', label: 'İrsaliye Yönetimi', end: false },
  { to: '/history', label: 'İşlem Geçmişi', end: false },
] as const;

export function Sidebar() {
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-slate-700 bg-slate-900">
      <div className="border-b border-slate-700 px-5 py-6">
        <p className="text-xs uppercase tracking-[0.25em] text-cyan-400">DocStream</p>
        <h1 className="text-lg font-bold text-white">Lojistik Kontrol</h1>
      </div>
      <nav className="flex flex-1 flex-col gap-1 p-3">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `rounded-lg px-4 py-3 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-cyan-500 text-slate-950'
                  : 'text-slate-300 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
