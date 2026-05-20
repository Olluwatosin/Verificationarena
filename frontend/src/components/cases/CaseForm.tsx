/**
 * CaseForm - Comprehensive form for creating verification cases
 */
import React, { useState } from 'react';
import { useCreateCase, useVerificationTypes, useRequestingOrganizations } from '../../api/hooks';
import { PrimaryButton } from '../PrimaryButton';
import { AlertCircle, CheckCircle, Upload } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const CaseForm: React.FC = () => {
  const navigate = useNavigate();
  const createCase = useCreateCase();
  const { data: vTypes } = useVerificationTypes();
  const { data: rOrgs } = useRequestingOrganizations();

  const [formData, setFormData] = useState({
    subject_name: '',
    subject_email: '',
    subject_phone: '',
    subject_country: 'Nigeria',
    subject_state: '',
    verification_type: '',
    issuing_authority: '',
    requesting_organization: '',
    verification_mode: 'ONSITE',
    payout_amount: '',
    currency: 'NGN',
    notes: '',
    priority: 'MEDIUM',
  });

  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    
    // Auto-set currency based on country
    if (name === 'subject_country') {
      const currencyMap: Record<string, string> = {
        'Nigeria': 'NGN',
        'Kenya': 'KES',
        'Ghana': 'GHS',
      };
      setFormData(prev => ({ ...prev, currency: currencyMap[value] || 'NGN' }));
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!formData.verification_type || !formData.requesting_organization) {
      setError('Please select verification type and organization.');
      return;
    }

    const submissionData = new FormData();
    // Use subject_name as a placeholder for a 'Case Title' if needed by backend
    Object.entries(formData).forEach(([key, value]) => {
      submissionData.append(key, value);
    });
    
    // Add a generated case_id if needed, or let backend handle it
    submissionData.append('case_id', `VF-${Date.now()}`);

    if (file) {
      submissionData.append('file', file);
    }

    try {
      await createCase.mutateAsync(submissionData);
      navigate('/cases');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to create case. Please check all fields.');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-8 rounded-xl shadow-lg border border-gray-200 space-y-6">
      <h2 className="text-2xl font-bold text-gray-900 border-b pb-4">Post New Verification Case</h2>
      
      {error && (
        <div className="p-4 bg-red-50 text-red-700 rounded-lg flex items-center gap-3 border border-red-100">
          <AlertCircle className="w-5 h-5" />
          <p className="text-sm font-medium">{error}</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Basic Info */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider">Subject Details</h3>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Subject Name (Title)</label>
            <input
              type="text"
              name="subject_name"
              required
              value={formData.subject_name}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="Full name of subject"
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <input
                type="email"
                name="subject_email"
                value={formData.subject_email}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input
                type="text"
                name="subject_phone"
                value={formData.subject_phone}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>
          </div>
        </div>

        {/* Region & Payout */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider">Region & Payout</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Region (Country)</label>
              <select
                name="subject_country"
                value={formData.subject_country}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none bg-white"
              >
                <option value="Nigeria">Nigeria</option>
                <option value="Kenya">Kenya</option>
                <option value="Ghana">Ghana</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Payout ({formData.currency})</label>
              <input
                type="number"
                name="payout_amount"
                required
                value={formData.payout_amount}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                placeholder="0.00"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">State / Province</label>
            <input
              type="text"
              name="subject_state"
              value={formData.subject_state}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="e.g. Lagos, Nairobi"
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Verification Config */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider">Verification Config</h3>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Verification Type</label>
            <select
              name="verification_type"
              required
              value={formData.verification_type}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none bg-white font-medium"
            >
              <option value="">Select Type...</option>
              <option value="EDU">Education (EDU)</option>
              <option value="EMP">Employment (EMP)</option>
              <option value="HL">Health Licence (HL)</option>
              <option value="GS">Good Standing (GS)</option>
              <option value="LB">Logbook (LB)</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Issuing Authority (e.g. University/Hospital)</label>
            <input
              type="text"
              name="issuing_authority"
              required
              value={formData.issuing_authority}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="The organization being verified"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1 italic text-blue-600">Requesting Organization (Who is paying?)</label>
            <select
              name="requesting_organization"
              required
              value={formData.requesting_organization}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none bg-blue-50"
            >
              <option value="">Select Organization...</option>
              {rOrgs?.results.map((o: any) => (
                <option key={o.id} value={o.id}>{o.name}</option>
              ))}
              {/* Fallback for dev */}
              {(!rOrgs?.results || rOrgs.results.length === 0) && <option value="default">Default Client Org</option>}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Verification Mode</label>
            <select
              name="verification_mode"
              value={formData.verification_mode}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none bg-white font-medium"
            >
              <option value="ONSITE">On-Site (Field Visit)</option>
              <option value="ONLINE">Online (Portal/Email)</option>
            </select>
          </div>
        </div>

        {/* Documentation */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider">Documentation</h3>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Upload Support Docs (PDF/Images)</label>
            <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-300 border-dashed rounded-lg hover:border-blue-400 transition-colors cursor-pointer relative">
              <input
                type="file"
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                onChange={handleFileChange}
                accept=".pdf,image/*"
              />
              <div className="space-y-1 text-center">
                <Upload className="mx-auto h-12 w-12 text-gray-400" />
                <div className="flex text-sm text-gray-600">
                  <span className="relative cursor-pointer bg-white rounded-md font-medium text-blue-600 hover:text-blue-500">
                    {file ? file.name : 'Upload a file'}
                  </span>
                </div>
                <p className="text-xs text-gray-500">PNG, JPG, PDF up to 10MB</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="space-y-4">
        <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider">Additional Instructions</h3>
        <textarea
          name="notes"
          rows={3}
          value={formData.notes}
          onChange={handleChange}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
          placeholder="Enter description and any special requirements for the field agent..."
        />
      </div>

      <div className="flex justify-end pt-6 border-t">
        <PrimaryButton 
          type="submit" 
          disabled={createCase.isPending}
          className="w-full md:w-auto px-12 py-3 text-lg"
        >
          {createCase.isPending ? 'Processing...' : 'Submit & Broadcast Case'}
        </PrimaryButton>
      </div>
    </form>
  );
};
