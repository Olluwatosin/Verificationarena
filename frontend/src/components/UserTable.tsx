/**
 * UserTable - Component for displaying and managing company users
 */
import React, { useState } from 'react';
import { useUsers, useUpdateUser, usePermissions, useUpdatePermission, useCurrentUser } from '../api/hooks';
import { Users, CheckCircle, XCircle, Globe, Shield, Settings } from 'lucide-react';
import { EditPermissionsModal } from './EditPermissionsModal';

export const UserTable: React.FC = () => {
  const { data: users, isLoading: usersLoading } = useUsers();
  const { data: currentUser } = useCurrentUser();
  const { data: permissions, isLoading: permsLoading } = usePermissions();
  const updateUser = useUpdateUser();
  const updatePermission = useUpdatePermission();
  const [editingUser, setEditingUser] = useState<string | null>(null);

  if (usersLoading || permsLoading) {
    return <div className="p-8 text-center text-gray-500 italic">Synchronizing 13 staff members...</div>;
  }

  // Helper to get permission record for a user
  const getUserPerm = (userId: string) => {
    return permissions?.results.find(p => p.user === userId);
  };

  const handleRoleChange = async (userId: string, newRole: string) => {
    const perm = getUserPerm(userId);
    if (perm) {
      await updatePermission.mutateAsync({
        id: perm.id,
        updates: { role: newRole as any }
      });
    }
  };

  const handleRegionChange = async (userId: string, newRegion: string) => {
    await updateUser.mutateAsync({
      id: userId,
      updates: { assigned_region: newRegion }
    });
  };

  const toggleField = async (userId: string, field: string, currentVal: boolean) => {
    const user = users?.results.find(u => u.id === userId);
    const perm = getUserPerm(userId);
    
    if (user?.id === currentUser?.id && user?.is_ceo) {
      const confirmSelf = window.confirm("SECURITY GUARD: You are about to REVOKE one of your own CEO permissions. This could lead to a system lockout. Are you absolutely sure?");
      if (!confirmSelf) return;
    }

    if (perm) {
      await updatePermission.mutateAsync({
        id: perm.id,
        updates: { [field]: !currentVal }
      });
    }
  };

  const regions = ['Nigeria', 'Kenya', 'Ghana', 'Other'];
  const roles = [
    { value: 'ADMIN', label: 'Admin' },
    { value: 'OPERATIONS', label: 'Operations' },
    { value: 'FREELANCER', label: 'Field Staff' }
  ];

  const currentUserToEdit = users?.results.find(u => u.id === editingUser);
  const currentPermToEdit = editingUser ? getUserPerm(editingUser) : null;

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden relative">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50 font-bold">
          <tr>
            <th className="px-6 py-4 text-left text-xs text-gray-500 uppercase tracking-wider">User</th>
            <th className="px-6 py-4 text-left text-xs text-gray-500 uppercase tracking-wider">Role Access</th>
            <th className="px-6 py-4 text-left text-xs text-gray-500 uppercase tracking-wider">Region Lock</th>
            <th className="px-6 py-4 text-left text-xs text-gray-500 uppercase tracking-wider">Actions</th>
            <th className="px-6 py-4 text-left text-xs text-gray-500 uppercase tracking-wider">Status</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {users?.results?.map((u) => {
            const userPerm = getUserPerm(u.id);
            return (
              <tr key={u.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="h-10 w-10 flex-shrink-0 bg-blue-100 rounded-full flex items-center justify-center">
                      <Users className="h-5 w-5 text-blue-600" />
                    </div>
                    <div className="ml-4">
                      <div className="text-sm font-bold text-gray-900">{u.first_name} {u.last_name}</div>
                      <div className="text-sm text-gray-500">{u.email}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center gap-2">
                    <Shield className="w-4 h-4 text-gray-400" />
                    <select
                      value={userPerm?.role || 'VIEWER'}
                      onChange={(e) => handleRoleChange(u.id, e.target.value)}
                      className="text-sm border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500 bg-transparent outline-none py-1"
                      disabled={u.is_ceo}
                    >
                      <option value="CEO" disabled={!u.is_ceo}>CEO</option>
                      {roles.map(r => (
                        <option key={r.value} value={r.value}>{r.label}</option>
                      ))}
                    </select>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center gap-2">
                    <Globe className="w-4 h-4 text-gray-400" />
                    <select
                      value={u.assigned_region || 'Other'}
                      onChange={(e) => handleRegionChange(u.id, e.target.value)}
                      className="text-sm border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500 bg-transparent outline-none py-1"
                      disabled={u.is_ceo}
                    >
                      {regions.map(r => (
                        <option key={r} value={r}>{r}</option>
                      ))}
                    </select>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <button
                    onClick={() => setEditingUser(u.id)}
                    className="flex items-center gap-1 px-3 py-1 bg-blue-50 text-blue-600 rounded-lg hover:bg-blue-100 transition-colors text-sm font-bold shadow-sm"
                  >
                    <Settings className="w-4 h-4" />
                    Edit Permissions
                  </button>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {u.is_active ? (
                    <span className="flex items-center text-green-600 text-xs font-bold uppercase tracking-wide">
                      <CheckCircle className="w-3.5 h-3.5 mr-1" />
                      Active
                    </span>
                  ) : (
                    <span className="flex items-center text-red-600 text-xs font-bold uppercase tracking-wide">
                      <XCircle className="w-3.5 h-3.5 mr-1" />
                      Inactive
                    </span>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>

      {/* Permissions Modal */}
      {editingUser && currentUserToEdit && currentPermToEdit && (
        <EditPermissionsModal
          user={currentUserToEdit}
          permission={currentPermToEdit}
          onClose={() => setEditingUser(null)}
          onToggle={(field, currentVal) => toggleField(currentUserToEdit.id, field, currentVal)}
        />
      )}

      {(!users?.results || users.results.length === 0) && (
        <div className="p-8 text-center text-gray-500 italic">No staff found. Please invite team members.</div>
      )}
    </div>
  );
};
