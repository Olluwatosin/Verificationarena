import React from 'react';
import { User, Permission } from '../types';
import { X, Lock, Key } from 'lucide-react';

interface EditPermissionsModalProps {
  user: User;
  permission: Permission;
  onClose: () => void;
  onToggle: (field: string, currentVal: boolean) => void;
}

export const EditPermissionsModal: React.FC<EditPermissionsModalProps> = ({
  user,
  permission,
  onClose,
  onToggle
}) => {
  const toggles = [
    { label: "Post New Case", sub: "Create business requests", field: "can_create_case", active: !!permission.can_create_case },
    { label: "Access Financials", sub: "View global payouts/revenue", field: "can_view_financial", active: !!permission.can_view_financial },
    { label: "Manage Users", sub: "Onboard or offboard others", field: "can_manage_users", active: !!permission.can_manage_users },
    { label: "Delete Cases", sub: "High-level admin destruction power", field: "can_reopen_case", active: !!permission.can_reopen_case }
  ];

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[60] p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden border border-gray-100">
        <div className="p-6 bg-gray-900 text-white flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
              <Lock className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold">Manage Access: {user.first_name}</h2>
              <p className="text-xs text-blue-300 font-medium uppercase tracking-widest">{permission.role} LEVEL</p>
            </div>
          </div>
          <button onClick={onClose} className="hover:rotate-90 transition-transform p-1">
            <X className="w-6 h-6" />
          </button>
        </div>
        
        <div className="p-8 space-y-6">
          <p className="text-sm text-gray-500 font-medium">Control granular power for this staff member. All changes take effect immediately.</p>
          
          <div className="space-y-4">
            {toggles.map((toggle) => (
              <div key={toggle.field} className="flex items-center justify-between p-4 bg-gray-50 rounded-xl border border-gray-100 hover:border-blue-200 transition-colors group">
                <div className="flex items-center gap-4">
                  <div className={`p-2 rounded-lg ${toggle.active ? 'bg-blue-100 text-blue-600' : 'bg-gray-200 text-gray-400'}`}>
                    <Key className="w-5 h-5" />
                  </div>
                  <div>
                    <p className="font-bold text-gray-900">{toggle.label}</p>
                    <p className="text-xs text-gray-500">{toggle.sub}</p>
                  </div>
                </div>
                <button
                  onClick={() => onToggle(toggle.field, toggle.active)}
                  className={`relative inline-flex h-7 w-12 items-center rounded-full transition-colors focus:outline-none ring-2 ring-transparent focus:ring-blue-500 ${
                    toggle.active ? 'bg-blue-600' : 'bg-gray-300'
                  }`}
                >
                  <span className={`inline-block h-5 w-5 transform rounded-full bg-white transition-transform ${
                    toggle.active ? 'translate-x-6' : 'translate-x-1'
                  }`} />
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="p-6 bg-gray-50 border-t flex justify-end">
          <button
            onClick={onClose}
            className="px-6 py-2 bg-gray-900 text-white font-bold rounded-lg hover:bg-black transition-colors shadow-md"
          >
            Finished
          </button>
        </div>
      </div>
    </div>
  );
};
