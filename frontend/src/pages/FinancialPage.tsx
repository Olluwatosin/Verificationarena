/**
 * FinancialPage - CEO Approval for Case Payouts
 */
import React from 'react';
import { useCases } from '../api/hooks';
import { StatusBadge } from '../components/StatusBadge';
import { DollarSign, CheckCircle, ListFilter } from 'lucide-react';

export const FinancialPage = () => {
  const { data: awaitingCases, isLoading } = useCases({ 
    status: 'AWAITING_CEO_APPROVAL',
    ordering: '-created_at' 
  });

  const handleBulkApprove = () => {
    alert('Processing Bulk Approval for all pending cases...');
  };

  return (
    <div className="p-8 space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Financial Approvals</h1>
          <p className="text-gray-500">Review and approve agent payouts for completed cases.</p>
        </div>
        <button
          onClick={handleBulkApprove}
          className="bg-green-600 text-white px-6 py-3 rounded-lg font-bold flex items-center space-x-2 hover:bg-green-700 transition-colors shadow-lg"
        >
          <CheckCircle className="w-5 h-5" />
          <span>BULK APPROVE ALL</span>
        </button>
      </div>

      {isLoading ? (
        <p className="text-lg">Loading financial data...</p>
      ) : awaitingCases?.results.length === 0 ? (
        <div className="bg-white p-12 text-center rounded-xl shadow-sm border border-dashed border-gray-300">
          <DollarSign className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <p className="text-xl font-medium text-gray-500">No cases awaiting CEO approval.</p>
        </div>
      ) : (
        <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Case ID</th>
                <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Country</th>
                <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Currency</th>
                <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Payout Amount</th>
                <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-4 text-right text-xs font-bold text-gray-500 uppercase tracking-wider">Action</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {awaitingCases?.results.map((c: any) => (
                <tr key={c.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap font-mono text-sm font-bold text-blue-600">{c.case_id}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">{c.address?.country || 'N/A'}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">{c.currency || 'USD'}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-black text-gray-900">{c.payout_amount || '150.00'}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <StatusBadge status={c.status} />
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right">
                    <button className="text-green-600 font-bold hover:underline">Approve</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
