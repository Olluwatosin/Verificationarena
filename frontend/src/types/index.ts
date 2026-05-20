/**
 * TypeScript interfaces for VeriFlow API data structures
 */

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  phone: string;
  company: string;
  company_name: string;
  is_active: boolean;
  is_ceo: boolean;
  can_invite_others: boolean;
  assigned_region: string;
  role?: string; // Optional for UI mapping
}

export interface Company {
  id: string;
  name: string;
  email: string;
  phone: string;
  address: string;
  is_active: boolean;
}

export interface Permission {
  id: string;
  user: string;
  user_email: string;
  user_name: string;
  company: string;
  company_name: string;
  role: 'CEO' | 'ADMIN' | 'MANAGER' | 'AGENT' | 'VIEWER' | 'OPERATIONS' | 'FREELANCER';
  can_view_financial: boolean;
  can_set_payment: boolean;
  can_mark_paid: boolean;
  can_export_financial: boolean;
  can_create_case: boolean;
  can_assign_case: boolean;
  can_approve_submission: boolean;
  can_reopen_case: boolean;
  can_generate_report: boolean;
  can_manage_users: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Case {
  id: string;
  case_id: string;
  company: string;
  company_name: string;
  verification_type: string;
  verification_type_name: string;
  verification_type_code: string;
  issuing_authority: string;
  requesting_organization: string | null;
  requesting_organization_name: string | null;
  subject_name: string;
  subject_email: string;
  subject_phone: string;
  subject_country: string;
  subject_state: string;
  target_address: string;
  verification_mode: 'ONLINE' | 'ONSITE';
  status: 'NEW' | 'ASSIGNED' | 'IN_PROGRESS' | 'SUBMITTED' | 'APPROVED' | 'COMPLETED' | 'PAID' | 'REOPENED' | 'POSTED_BY_CEO' | 'ADMIN_POOL' | 'REGIONAL_POOL';
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT';
  assigned_to: string | null;
  assigned_to_name: string | null;
  sla_deadline: string | null;
  payment_amount: number | null;
  payout_amount: number | null;
  payment_status: 'PENDING' | 'PAID' | 'FAILED' | null;
  notes: string;
  remarks: string;
  created_at: string;
  updated_at: string;
}

export interface Notification {
  id: string;
  company: string;
  recipient: string;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  read_at: string | null;
  created_at: string;
}

export interface FinancialSummary {
  id: string;
  company: string;
  period_start: string;
  period_end: string;
  total_cases: number;
  completed_cases: number;
  total_revenue: string;
  total_payouts: string;
  net_profit: string;
}

export interface Document {
  id: string;
  case: string;
  uploaded_by: string;
  uploaded_by_name: string;
  file_name: string;
  file_type: string;
  file_size: number;
  description: string;
  is_verified: boolean;
  created_at: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ApiError {
  error?: string;
  detail?: string;
  [key: string]: any;
}

export interface DashboardStats {
  total_cases: number;
  active_cases: number;
  completed_cases: number;
  pending_payments: number;
  total_revenue: string;
  avg_completion_time: number;
  sla_compliance_rate: number;
}
