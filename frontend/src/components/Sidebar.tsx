/**
 * Sidebar navigation
 */
import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, Briefcase, DollarSign, Users, 
  FileText, Bell, Settings, LogOut, Globe
} from 'lucide-react';
import { useAuthStore, useUIStore } from '../store';

export const Sidebar = () => {
  const location = useLocation();
  const { user, permissions, logout } = useAuthStore();
  const { sidebarOpen } = useUIStore();

  if (!sidebarOpen) return null;

  const isCEO = user?.is_ceo && (permissions?.role === 'ADMIN' || permissions?.role === 'CEO');

  const navItems = [
    { path: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/cases', icon: Briefcase, label: 'Cases' },
    { path: '/financial', icon: DollarSign, label: 'Financial' },
    { path: '/analytics', icon: Globe, label: 'Analytics' },
    { path: '/permissions', icon: Users, label: 'Permissions' },
    { path: '/documents', icon: FileText, label: 'Documents' },
    { path: '/notifications', icon: Bell, label: 'Notifications' },
  ];

  const displayRole = user?.is_ceo ? 'Agency CEO' : (permissions?.role || 'Staff');

  return (
    <div className="w-64 bg-gray-900 text-white h-screen flex flex-col">
      <div className="p-4 border-b border-gray-800">
        <h1 className="text-xl font-bold">VeriFlow</h1>
        <p className="text-xs text-gray-400 mt-1">{user?.company_name}</p>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800 hover:text-white'
              }`}
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-gray-800">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
            {user?.first_name?.[0]}{user?.last_name?.[0]}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">{user?.first_name} {user?.last_name}</p>
            <p className="text-xs text-gray-400 truncate">{displayRole}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-2 px-3 py-2 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors"
        >
          <LogOut className="w-5 h-5" />
          <span>Logout</span>
        </button>
      </div>
    </div>
  );
};
