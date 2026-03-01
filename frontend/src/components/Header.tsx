/**
 * Header component
 */
import { Menu } from 'lucide-react';
import { useUIStore } from '../store';
import { NotificationBell } from './NotificationBell';

export const Header = () => {
  const { toggleSidebar } = useUIStore();

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <button
          onClick={toggleSidebar}
          className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-4">
          <NotificationBell />
        </div>
      </div>
    </header>
  );
};
