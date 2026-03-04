/**
 * Cases list page
 */
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useCases } from '../api/hooks';
import { useAuthStore } from '../store';
import { StatusBadge } from '../components/StatusBadge';
import { SLAIndicator } from '../components/SLAIndicator';
import { Search } from 'lucide-react';
import { formatDate } from '../utils/helpers';

export const CasesPage = () => {
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  
  const { data: cases, isLoading } = useCases({ 
    search, 
    status: statusFilter || undefined 
  });
  const { permissions } = useAuthStore();

  // Only CEO can create cases
  const canCreateCase = permissions?.role === 'CEO';

  if (isLoading) {
    return <div className="p-6">Loading cases...</div>;
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Cases</h1>
        {canCreateCase && (
          <Link
            to="/cases/new"
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            New Case
          </Link>
        )}
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-lg shadow space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <input
              type="text"
              placeholder="Search cases..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="">All Statuses</option>
            <option value="NEW">New</option>
            <option value="READY_FOR_ASSIGNMENT">Ready for Assignment</option>
            <option value="ASSIGNED">Assigned</option>
            <option value="IN_PROGRESS">In Progress</option>
            <option value="PENDING_OPERATION_APPROVAL">Pending Operation Approval</option>
            <option value="PENDING_ADMIN_APPROVAL">Pending Admin Approval</option>
            <option value="COMPLETED">Completed</option>
            <option value="SENT">Sent</option>
            <option value="PAID">Paid</option>
            <option value="REOPENED">Reopened</option>
          </select>
        </div>
      </div>

      {/* Cases Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Case ID</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Subject</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Location</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Mode</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">SLA</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {cases?.results.map((case_) => (
              <tr key={case_.id} className="hover:bg-gray-50">
                <td className="px-6 py-4">
                  <Link to={`/cases/${case_.id}`} className="text-blue-600 hover:text-blue-800 font-medium">
                    {case_.case_id}
                  </Link>
                </td>
                <td className="px-6 py-4">
                  <div>
                    <p className="text-sm font-medium text-gray-900">{case_.subject_name}</p>
                    <p className="text-xs text-gray-500">{case_.subject_email}</p>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm text-gray-900">
                    {case_.subject_state && <p>{case_.subject_state}</p>}
                    {case_.subject_country && <p className="text-xs text-gray-500">{case_.subject_country}</p>}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    case_.verification_mode === 'ONLINE' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-purple-100 text-purple-800'
                  }`}>
                    {case_.verification_mode}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-gray-900">{case_.verification_type_name}</td>
                <td className="px-6 py-4">
                  <StatusBadge status={case_.status} />
                </td>
                <td className="px-6 py-4">
                  <SLAIndicator deadline={case_.sla_deadline} />
                </td>
                <td className="px-6 py-4 text-sm text-gray-500">{formatDate(case_.created_at)}</td>
                <td className="px-6 py-4">
                  <Link
                    to={`/cases/${case_.id}`}
                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                  >
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {cases?.results.length === 0 && (
          <div className="p-8 text-center text-gray-500">
            No cases found
          </div>
        )}
      </div>

      {/* Pagination */}
      {cases && cases.count > 20 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-700">
            Showing {cases.results.length} of {cases.count} cases
          </p>
          <div className="flex gap-2">
            <button
              disabled={!cases.previous}
              className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50"
            >
              Previous
            </button>
            <button
              disabled={!cases.next}
              className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
