// pages/CaseCreatePage.tsx - Placeholder page for creating a new case.

import { Link } from 'react-router-dom';

export const CaseCreatePage = () => {
  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">New Case</h1>
      <div className="bg-white rounded-lg shadow p-6 space-y-3">
        <p className="text-gray-700">
          Case creation UI is being finalized for the updated workflow (team-aware intake and assignment).
        </p>
        <p className="text-gray-700">
          For now, create cases through the API or admin while we complete this form end-to-end.
        </p>
        <Link to="/cases" className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
          Back to Cases
        </Link>
      </div>
    </div>
  );
};
