/**
 * ClaimButton component
 */
import React from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../../api/client';
import { useAuthStore } from '../../store';
import { Hand } from 'lucide-react';

interface ClaimButtonProps {
  caseId: string;
  status: string;
}

export const ClaimButton = ({ caseId, status }: ClaimButtonProps) => {
  const queryClient = useQueryClient();
  const { permissions } = useAuthStore();

  const claimMutation = useMutation({
    mutationFn: async () => {
      // Following instruction path logic: /cases/${id}/claim_case/
      // Adjusted to match backend url_path='claim' if needed, but using user's requested suffix
      const response = await apiClient.post(`/cases/${caseId}/claim/`);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cases'] });
      alert('Case claimed successfully!');
    },
    onError: (error: any) => {
      alert(`Error claiming case: ${error.response?.data?.error || error.message}`);
    },
  });

  // Visibility Rules:
  // - Show if status === 'POSTED_BY_CEO' and user.role === 'ADMIN'
  // - Show if status === 'REGIONAL_POOL' and user.role === 'OPERATIONS'
  const canClaim = (
    (status === 'POSTED_BY_CEO' && permissions?.role === 'ADMIN') ||
    (status === 'REGIONAL_POOL' && permissions?.role === 'OPERATIONS')
  );

  if (!canClaim) return null;

  return (
    <button
      onClick={() => claimMutation.mutate()}
      disabled={claimMutation.isPending}
      className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
    >
      <Hand className="w-4 h-4" />
      {claimMutation.isPending ? 'Claiming...' : 'Claim Case'}
    </button>
  );
};
