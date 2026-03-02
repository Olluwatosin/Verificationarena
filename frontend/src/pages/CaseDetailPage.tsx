/**
 * Case Detail page
 */
import { useParams } from 'react-router-dom';
import { useCase, useUpdateCaseStatus } from '../api/hooks';
import { StatusBadge } from '../components/StatusBadge';
import { SLAIndicator } from '../components/SLAIndicator';
import { formatDateTime, formatCurrency } from '../utils/helpers';
import { ArrowLeft, User, Mail, Phone, Calendar, DollarSign } from 'lucide-react';
import { Link } from 'react-router-dom';

export const CaseDetailPage = () => {
  const { id } = useParams<{ id: string }>();
  const { data: case_, isLoading } = useCase(id!);
  const updateStatus = useUpdateCaseStatus();

  if (isLoading) {
    return <div className="p-6">Loading case...</div>;
  }

  if (!case_) {
    return <div className="p-6">Case not found</div>;
  }

  const handleStatusChange = (action: string) => {
    if (confirm(`Are you sure you want to ${action} this case?`)) {
      updateStatus.mutate({ id: case_.id, action });
    }
  };

  return (
    <div className="p-6 space-y-6">
      <Link to="/cases" className="inline-flex items-center gap-2 text-blue-600 hover:text-blue-800">
        <ArrowLeft className="w-4 h-4" />
        Back to Cases
      </Link>

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{case_.case_id}</h1>
          <p className="text-gray-600 mt-1">{case_.verification_type_name}</p>
        </div>
        <StatusBadge status={case_.status} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Info */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Subject Information</h2>
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <User className="w-5 h-5 text-gray-400" />
                <div>
                  <p className="text-sm text-gray-600">Name</p>
                  <p className="font-medium text-gray-900">{case_.subject_name}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Mail className="w-5 h-5 text-gray-400" />
                <div>
                  <p className="text-sm text-gray-600">Email</p>
                  <p className="font-medium text-gray-900">{case_.subject_email}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Phone className="w-5 h-5 text-gray-400" />
                <div>
                  <p className="text-sm text-gray-600">Phone</p>
                  <p className="font-medium text-gray-900">{case_.subject_phone}</p>
                </div>
              </div>
              {case_.subject_state && (
                <div>
                  <p className="text-sm text-gray-600">Location</p>
                  <p className="font-medium text-gray-900">
                    {case_.subject_state}{case_.subject_country && `, ${case_.subject_country}`}
                  </p>
                </div>
              )}
              <div>
                <p className="text-sm text-gray-600">Verification Mode</p>
                <span className={`inline-block px-2 py-1 text-xs font-medium rounded-full mt-1 ${
                  case_.verification_mode === 'ONLINE' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-purple-100 text-purple-800'
                }`}>
                  {case_.verification_mode}
                </span>
              </div>
            </div>
          </div>

          {case_.remarks && (
            <div className="bg-white p-6 rounded-lg shadow">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Remarks</h2>
              <p className="text-gray-700 whitespace-pre-wrap">{case_.remarks}</p>
            </div>
          )}

          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Case Timeline</h2>
            <div className="space-y-4">
              <div className="flex gap-4">
                <div className="w-2 h-2 bg-blue-600 rounded-full mt-2"></div>
                <div>
                  <p className="font-medium text-gray-900">Case Created</p>
                  <p className="text-sm text-gray-600">{formatDateTime(case_.created_at)}</p>
                </div>
              </div>
              {case_.assigned_to_name && (
                <div className="flex gap-4">
                  <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
                  <div>
                    <p className="font-medium text-gray-900">Assigned to {case_.assigned_to_name}</p>
                    <p className="text-sm text-gray-600">{formatDateTime(case_.updated_at)}</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Details</h2>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600">Priority</p>
                <p className="font-medium text-gray-900">{case_.priority}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Company</p>
                <p className="font-medium text-gray-900">{case_.company_name}</p>
              </div>
              {case_.requesting_organization_name && (
                <div>
                  <p className="text-sm text-gray-600">Requesting Org</p>
                  <p className="font-medium text-gray-900">{case_.requesting_organization_name}</p>
                </div>
              )}
              {case_.sla_deadline && (
                <div>
                  <p className="text-sm text-gray-600 mb-1">SLA Deadline</p>
                  <SLAIndicator deadline={case_.sla_deadline} />
                </div>
              )}
            </div>
          </div>

          {case_.payment_amount && (
            <div className="bg-white p-6 rounded-lg shadow">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Payment</h2>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <DollarSign className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">Amount</p>
                    <p className="text-xl font-bold text-gray-900">
                      {formatCurrency(case_.payment_amount)}
                    </p>
                  </div>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Status</p>
                  <p className="font-medium text-gray-900">{case_.payment_status || 'Pending'}</p>
                </div>
              </div>
            </div>
          )}

          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Actions</h2>
            <div className="space-y-2">
              {case_.status === 'NEW' && (
                <button
                  onClick={() => handleStatusChange('assign')}
                  className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Assign Case
                </button>
              )}
              {case_.status === 'SUBMITTED' && (
                <button
                  onClick={() => handleStatusChange('approve')}
                  className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
                >
                  Approve
                </button>
              )}
              {case_.status === 'COMPLETED' && (
                <button
                  onClick={() => handleStatusChange('mark_paid')}
                  className="w-full px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700"
                >
                  Mark as Paid
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
