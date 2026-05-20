/**
 * CaseCreatePage - Page for creating new verification cases
 */
import React from 'react';
import { CaseForm } from '../components/cases/CaseForm';

export const CaseCreatePage = () => {
  return (
    <div className="p-8 max-w-5xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Create New Verification</h1>
        <p className="text-gray-500 mt-1">Initiate a new subject verification across our regional network.</p>
      </div>
      
      <CaseForm />
    </div>
  );
};
