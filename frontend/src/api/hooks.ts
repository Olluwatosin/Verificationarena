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
      const { data } = await apiClient.post<AuthTokens>('auth/token/', credentials);
      return data;
    },
    onSuccess: (data) => {
      localStorage.setItem('token', data.access);
      localStorage.setItem('refresh_token', data.refresh);
    },
  });
};

export const useCurrentUser = () => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: async () => {
      const { data } = await apiClient.get<User>('auth/users/me/');
      return data;
    },
  });
};

export const useMyPermissions = () => {
  return useQuery({
    queryKey: ['myPermissions'],
    queryFn: async () => {
      const { data } = await apiClient.get<Permission>('permissions/permissions/my_permissions/');
      return data;
    },
  });
};
// Cases
export const useCases = (params?: Record<string, any>, options?: any) => {
  return useQuery({
    queryKey: ['cases', params],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<Case>>('cases/cases/', { params });
      return data;
    },
    ...options
  });
};

export const useCreateCase = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (formData: FormData) => {
      const { data } = await apiClient.post<Case>('cases/cases/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cases'] });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};

// Documents
export const useDocuments = (params?: Record<string, any>) => {
  return useQuery({
    queryKey: ['documents', params],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<any>>('documents/', { params });
      return data;
    },
  });
};

// Verification
export const useVerificationTypes = () => {
  return useQuery({
    queryKey: ['verificationTypes'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<any>>('verification/types/');
      return data;
    },
  });
};

// Companies / Requesting Orgs
export const useRequestingOrganizations = () => {
  return useQuery({
    queryKey: ['requestingOrganizations'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<any>>('companies/requesting-organizations/');
      return data;
    },
  });
};

export const useCase = (id?: string) => {
  return useQuery({
    queryKey: ['case', id],
    queryFn: async () => {
      const { data } = await apiClient.get<Case>(`cases/cases/${id}/`);
      return data;
    },
    enabled: !!id,
  });
};

export const useUpdateCaseStatus = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, action }: { id: string; action: string }) => {
      const { data } = await apiClient.post(`cases/cases/${id}/${action}/`);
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
      const { data } = await apiClient.get<PaginatedResponse<Notification>>('notifications/notifications/');
      return data;
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  });
};

export const useMarkNotificationRead = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await apiClient.post(`notifications/notifications/${id}/read/`);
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
      const { data } = await apiClient.get<PaginatedResponse<FinancialSummary>>('financial/summaries/', { params });
      return data;
    },
  });
};

// Dashboard
export const useDashboardStats = () => {
  return useQuery({
    queryKey: ['dashboardStats'],
    queryFn: async () => {
      const { data } = await apiClient.get<DashboardStats>('cases/cases/dashboard_stats/');
      return data;
    },
  });
};

// Users
export const useUsers = () => {
  return useQuery({
    queryKey: ['users'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<User>>('auth/users/');
      return data;
    },
  });
};

export const useCreateUser = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (userData: any) => {
      const { data } = await apiClient.post<User>('auth/users/', userData);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
    },
  });
};

export const useUpdateUser = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, updates }: { id: string; updates: Partial<User> }) => {
      const { data } = await apiClient.patch(`auth/users/${id}/`, updates);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
    },
  });
};

// Permissions
export const usePermissions = () => {
  return useQuery({
    queryKey: ['permissions'],
    queryFn: async () => {
      const { data } = await apiClient.get<PaginatedResponse<Permission>>('permissions/permissions/');
      return data;
    },
  });
};

export const useUpdatePermission = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, updates }: { id: string; updates: Partial<Permission> }) => {
      const { data } = await apiClient.patch(`permissions/permissions/${id}/`, updates);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['permissions'] });
    },
  });
};
