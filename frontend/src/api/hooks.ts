/**
 * React Query hooks for API calls
 */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from './client';
import type { 
  User, Case, Permission, Notification, FinancialSummary, 
  PaginatedResponse, LoginCredentials, AuthTokens, DashboardStats 
} from '../types';

// Auth
export const useLogin = () => {
  return useMutation({
    mutationFn: async (credentials: LoginCredentials) => {
      const { data } = await apiClient.post<AuthTokens>('/auth/token/', credentials);
      return data;
    },
  });
};

export const useCurrentUser = () => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: async () => {
      const { data } = await apiClient.get<User>('/auth/users/me/');
      return data;
    },
  });
};

export const useMyPermissions = () => {
  return useQuery({
    queryKey: ['myPermissions'],
    queryFn: async () => {
      const { data } = await apiClient.get<Permission>('/permissions/permissions/my_permissions/');
      return data;
    },
  });
};

// Cases
export const useCases = (params?: Record<string, any>) => {
  return useQuery({
    queryKey: ['cases', params],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<Case>>('/cases/cases/', { params });
      return data;
    },
  });
};

export const useCase = (id: string) => {
  return useQuery({
    queryKey: ['case', id],
    queryFn: async () => {
      const { data } = await apiClient.get<Case>(`/cases/cases/${id}/`);
      return data;
    },
    enabled: !!id,
  });
};

export const useUpdateCaseStatus = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, action }: { id: string; action: string }) => {
      const { data } = await apiClient.post(`/cases/cases/${id}/${action}/`);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cases'] });
    },
  });
};

// Notifications
export const useNotifications = () => {
  return useQuery({
    queryKey: ['notifications'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<Notification>>('/notifications/notifications/');
      return data;
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  });
};

export const useMarkNotificationRead = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await apiClient.post(`/notifications/notifications/${id}/mark_read/`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

// Financial
export const useFinancialSummary = (params?: Record<string, any>) => {
  return useQuery({
    queryKey: ['financialSummary', params],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<FinancialSummary>>('/financial/summaries/', { params });
      return data;
    },
  });
};

// Dashboard
export const useDashboardStats = () => {
  return useQuery({
    queryKey: ['dashboardStats'],
    queryFn: async () => {
      const { data } = await apiClient.get<DashboardStats>('/cases/cases/dashboard_stats/');
      return data;
    },
  });
};

// Permissions
export const usePermissions = () => {
  return useQuery({
    queryKey: ['permissions'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<Permission>>('/permissions/permissions/');
      return data;
    },
  });
};

export const useUpdatePermission = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, updates }: { id: string; updates: Partial<Permission> }) => {
      const { data } = await apiClient.patch(`/permissions/permissions/${id}/`, updates);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['permissions'] });
    },
  });
};
