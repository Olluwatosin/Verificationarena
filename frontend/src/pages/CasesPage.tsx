/**
 * Cases list page - Hardwired to API
 */
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useCases } from '../api/hooks';
import { useAuthStore } from '../store';
import { StatusBadge } from '../components/StatusBadge';
import { PrimaryButton } from '../components/PrimaryButton';
import { Search, Plus, Loader2 } from 'lucide-react';

export const CasesPage = () => {
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  
  // Hardwired with refetchOnWindowFocus
  const { data: cases, isLoading } = useCases({ 
    search, 
    status: statusFilter || undefined 
  }, { refetchOnWindowFocus: true });

  const { data: fallbackCases } = useCases({ 
    page_size: 10 
  }, { refetchOnWindowFocus: true });

  const { user, permissions } = useAuthStore();

  const displayCases = cases?.results && cases.results.length > 0 
    ? cases.results 
    : (fallbackCases?.results || []);

  // Only CEO can create cases
  const canCreateCase = user?.is_ceo || permissions?.role === 'CEO';

  if (isLoading && displayCases.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center p-20 space-y-4">
        <Loader2 className="w-10 h-10 text-blue-600 animate-spin" />
        <p className="text-gray-500 font-medium italic text-center">Hardwiring data stream...<br/>Pulling 10 CEO cases</p>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Cases</h1>
        {canCreateCase && (
          <Link to="/cases/new">
            <PrimaryButton icon={Plus}>
              + New Verification Case
            </PrimaryButton>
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
          <thead className="bg-gray-50 border-b">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">File ID</th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Type</th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Issuing Authority</th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Mode</th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {displayCases.map((case_) => (
              <tr key={case_.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4 whitespace-nowrap">
                  <Link to={`/cases/${case_.id}`} className="text-blue-600 hover:text-blue-800 font-bold">
                    {case_.case_id}
                  </Link>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 font-medium">
                  {case_.verification_type}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                  {case_.target_address}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  <span className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${
                    (case_.verification_mode || 'ONSITE') === 'ONSITE' ? 'bg-orange-100 text-orange-700' : 'bg-green-100 text-green-700'
                  }`}>
                    {case_.verification_mode || 'ONSITE'}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <StatusBadge status={case_.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {displayCases.length === 0 && !isLoading && (
          <div className="p-20 text-center flex flex-col items-center justify-center space-y-2">
            <Loader2 className="w-8 h-8 text-gray-300 animate-spin" />
            <p className="text-gray-400 italic">No cases detected in current stream.</p>
          </div>
        )}
      </div>

      {/* Pagination (Simplified/Hidden if using hardwired 10) */}
      {cases && cases.count > 10 && !search && !statusFilter && (
        <div className="p-4 bg-gray-50 border-t text-center">
          <p className="text-xs text-gray-500 font-medium italic">Showing hardwired CEO cases. Use search to find more.</p>
        </div>
      )}
    </div>
  );
};
