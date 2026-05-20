/**
 * Utility functions
 */
import { format, formatDistanceToNow, differenceInHours } from 'date-fns';

export const formatDate = (date: string | Date) => {
  return format(new Date(date), 'MMM dd, yyyy');
};

export const formatDateTime = (date: string | Date) => {
  return format(new Date(date), 'MMM dd, yyyy HH:mm');
};

export const formatRelativeTime = (date: string | Date) => {
  return formatDistanceToNow(new Date(date), { addSuffix: true });
};

export const formatCurrency = (amount: number | string) => {
  const num = typeof amount === 'string' ? parseFloat(amount) : amount;
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(num);
};

export const getStatusColor = (status: string): string => {
  const colors: Record<string, string> = {
    NEW: 'bg-blue-100 text-blue-800',
    ASSIGNED: 'bg-purple-100 text-purple-800',
    IN_PROGRESS: 'bg-yellow-100 text-yellow-800',
    SUBMITTED: 'bg-indigo-100 text-indigo-800',
    APPROVED: 'bg-green-100 text-green-800',
    COMPLETED: 'bg-teal-100 text-teal-800',
    PAID: 'bg-emerald-100 text-emerald-800',
    REOPENED: 'bg-orange-100 text-orange-800',
    POSTED_BY_CEO: 'animate-pulse bg-blue-600 text-white',
    ADMIN_POOL: 'bg-purple-600 text-white',
    REGIONAL_POOL: 'bg-orange-600 text-white',
    PENDING_OPERATION_APPROVAL: 'animate-pulse bg-orange-500 text-white font-bold',
    PENDING_ADMIN_APPROVAL: 'bg-amber-500 text-white',
    SENT: 'bg-green-600 text-white',
    PAID: 'bg-emerald-600 text-white',
  };
  return colors[status] || 'bg-gray-100 text-gray-800';
};

export const getPriorityColor = (priority: string): string => {
  const colors: Record<string, string> = {
    LOW: 'bg-gray-100 text-gray-800',
    MEDIUM: 'bg-blue-100 text-blue-800',
    HIGH: 'bg-orange-100 text-orange-800',
    URGENT: 'bg-red-100 text-red-800',
  };
  return colors[priority] || 'bg-gray-100 text-gray-800';
};

export const getSLAStatus = (deadline: string | null): {
  status: 'safe' | 'warning' | 'critical' | 'overdue';
  hoursLeft: number;
} => {
  if (!deadline) return { status: 'safe', hoursLeft: 999 };
  
  const hoursLeft = differenceInHours(new Date(deadline), new Date());
  
  if (hoursLeft < 0) return { status: 'overdue', hoursLeft };
  if (hoursLeft < 24) return { status: 'critical', hoursLeft };
  if (hoursLeft < 48) return { status: 'warning', hoursLeft };
  return { status: 'safe', hoursLeft };
};

export const getSLAColor = (status: 'safe' | 'warning' | 'critical' | 'overdue'): string => {
  const colors = {
    safe: 'text-green-600',
    warning: 'text-yellow-600',
    critical: 'text-orange-600',
    overdue: 'text-red-600',
  };
  return colors[status];
};

export const truncate = (str: string, length: number) => {
  return str.length > length ? str.substring(0, length) + '...' : str;
};
