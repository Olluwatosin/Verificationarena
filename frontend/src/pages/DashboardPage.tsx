/**
 * Executive Dashboard
 */
import React, { useState } from 'react';
import { useDashboardStats, useCases } from '../api/hooks';
import { useAuthStore } from '../store';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, Briefcase, CheckCircle, DollarSign, Plus } from 'lucide-react';
import { formatCurrency } from '../utils/helpers';
import { CountryFilter } from '../components/CountryFilter';
import { StatusBadge } from '../components/StatusBadge';
import { ClaimButton } from '../components/cases/ClaimButton';
import { PrimaryButton } from '../components/PrimaryButton';
import { Link } from 'react-router-dom';

export const DashboardPage = () => {
  const { user } = useAuthStore();
  const [selectedCountry, setSelectedCountry] = useState('');
  const { data: stats, isLoading } = useDashboardStats();
  const { data: recentCases } = useCases({ 
    page_size: 5, 
    ordering: '-created_at',
    subject_country: selectedCountry || undefined,
  });
  const { data: fallbackCases } = useCases({ page_size: 5 });

  const displayCases = recentCases?.results && recentCases.results.length > 0
    ? recentCases.results
    : (fallbackCases?.results || []);

  if (isLoading) {
    return <div className="p-6 text-center">Loading Executive Insights...</div>;
  }

  const statusData = [
    { name: 'New', value: 12, color: '#3B82F6' },
    { name: 'In Progress', value: 25, color: '#EAB308' },
    { name: 'Completed', value: 45, color: '#10B981' },
    { name: 'Paid', value: 38, color: '#059669' },
  ];

  const canPostCase = user?.is_ceo;

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Executive Dashboard</h1>
        <div className="flex items-center gap-4">
          {canPostCase && (
            <Link to="/cases/new">
              <PrimaryButton icon={Plus}>
                + New Verification Case
              </PrimaryButton>
            </Link>
          )}
          <span className="text-sm font-medium text-gray-500">Filter By Region:</span>
          <CountryFilter value={selectedCountry} onChange={setSelectedCountry} />
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Cases</p>
              <p className="text-2xl font-bold text-gray-900">{stats?.total_cases || 0}</p>
            </div>
            <Briefcase className="w-10 h-10 text-blue-600" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Active Cases</p>
              <p className="text-2xl font-bold text-gray-900">{stats?.active_cases || 0}</p>
            </div>
            <TrendingUp className="w-10 h-10 text-yellow-600" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Completed</p>
              <p className="text-2xl font-bold text-gray-900">{stats?.completed_cases || 0}</p>
            </div>
            <CheckCircle className="w-10 h-10 text-green-600" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Revenue</p>
              <p className="text-2xl font-bold text-gray-900">
                {formatCurrency(stats?.total_revenue || 0)}
              </p>
            </div>
            <DollarSign className="w-10 h-10 text-emerald-600" />
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Case Status Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={statusData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {statusData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">SLA Compliance</h2>
          <div className="flex items-center justify-center h-[300px]">
            <div className="text-center">
              <div className="text-5xl font-bold text-green-600">
                {stats?.sla_compliance_rate || 0}%
              </div>
              <p className="text-gray-600 mt-2">On-time completion rate</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Cases */}
      <div className="bg-white rounded-lg shadow">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Recent Cases</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Case ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Subject</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Authority / Type</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {displayCases.map((case_) => (
                <tr key={case_.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900 font-medium">{case_.case_id}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{case_.subject_name}</td>
                  <td className="px-6 py-4 text-sm">
                    <div className="font-bold text-gray-900">{case_.verification_type_name}</div>
                    <div className="text-xs text-gray-500">{case_.issuing_authority}</div>
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <StatusBadge status={case_.status} />
                  </td>
                  <td className="px-6 py-4 text-right">
                    <ClaimButton caseId={case_.id} status={case_.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
