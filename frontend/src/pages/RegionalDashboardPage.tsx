/**
 * Regional Dashboard - Marketplace for Ops/Admin
 */
import React, { useState } from 'react';
import { useCases } from '../api/hooks';
import { StatusBadge } from '../components/StatusBadge';
import { ClaimButton } from '../components/cases/ClaimButton';
import { CountryFilter } from '../components/CountryFilter';
import { ShoppingBag } from 'lucide-react';

export const RegionalDashboardPage = () => {
  const [selectedCountry, setSelectedCountry] = useState('');
  
  // Marketplace = REGIONAL_POOL cases
  const { data: marketplaceCases, isLoading } = useCases({ 
    status: 'REGIONAL_POOL',
    subject_country: selectedCountry || undefined,
    ordering: '-created_at' 
  });

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <ShoppingBag className="w-8 h-8 text-orange-600" />
          <h1 className="text-2xl font-bold text-gray-900">Regional Marketplace</h1>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-sm font-medium text-gray-500 text-uppercase">Pool Region:</span>
          <CountryFilter value={selectedCountry} onChange={setSelectedCountry} />
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="p-4 border-b border-gray-100 bg-gray-50">
          <h2 className="text-lg font-semibold text-gray-800">Available Claims</h2>
        </div>
        
        {isLoading ? (
          <div className="p-10 text-center">Loading marketplace...</div>
        ) : marketplaceCases?.results.length === 0 ? (
          <div className="p-20 text-center">
            <p className="text-gray-400 font-medium">No unclaimed cases available for this region</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="bg-gray-50 text-xs font-semibold uppercase text-gray-500 border-b border-gray-100">
                <tr>
                  <th className="px-6 py-3">Case ID</th>
                  <th className="px-6 py-3">Subject</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3">Priority</th>
                  <th className="px-6 py-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {marketplaceCases?.results.map(c => (
                  <tr key={c.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4 text-sm font-bold text-gray-900">{c.case_id}</td>
                    <td className="px-6 py-4 text-sm text-gray-600">{c.subject_name}</td>
                    <td className="px-6 py-4">
                      <StatusBadge status={c.status} />
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-600">{c.priority}</td>
                    <td className="px-6 py-4 text-right">
                      <ClaimButton caseId={c.id} status={c.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
