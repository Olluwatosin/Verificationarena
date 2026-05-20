import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const COUNTRIES = [
  'Nigeria', 'Kenya', 'South Africa', 'Ghana', 'Egypt', 'Ethiopia', 'Tanzania', 'Uganda', 'Rwanda', 'Other'
];

export const FreelancerSignup = () => {
  const [formData, setFormData] = useState({
    fullName: '',
    phone: '',
    country: ''
  });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    // Simulate API call
    setTimeout(() => {
      setLoading(false);
      navigate('/waiting-room');
    }, 1500);
  };

  return (
    <div className="min-h-screen bg-white flex flex-col items-center p-6">
      <div className="w-full max-w-md space-y-8 mt-10">
        <div className="text-center">
          <h1 className="text-4xl font-extrabold text-black mb-2">Join VeriFlow</h1>
          <p className="text-xl text-gray-700">Become a Verification Agent</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-xl font-bold text-black mb-2">
              Full Name
            </label>
            <input
              type="text"
              required
              className="w-full h-16 px-4 text-xl border-4 border-black rounded-none focus:ring-0 focus:border-blue-600 bg-gray-50"
              placeholder="e.g. John Doe"
              value={formData.fullName}
              onChange={(e) => setFormData({ ...formData, fullName: e.target.value })}
            />
          </div>

          <div>
            <label className="block text-xl font-bold text-black mb-2">
              Phone Number
            </label>
            <input
              type="tel"
              required
              className="w-full h-16 px-4 text-xl border-4 border-black rounded-none focus:ring-0 focus:border-blue-600 bg-gray-50"
              placeholder="+234 ..."
              value={formData.phone}
              onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
            />
          </div>

          <div>
            <label className="block text-xl font-bold text-black mb-2">
              Country
            </label>
            <select
              required
              className="w-full h-16 px-4 text-xl border-4 border-black rounded-none focus:ring-0 focus:border-blue-600 bg-gray-50 appearance-none"
              value={formData.country}
              onChange={(e) => setFormData({ ...formData, country: e.target.value })}
            >
              <option value="">Select Country</option>
              {COUNTRIES.map(c => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full h-20 bg-black text-white text-2xl font-black uppercase tracking-widest hover:bg-gray-900 transition-colors disabled:bg-gray-400 mt-8"
          >
            {loading ? 'Processing...' : 'Register Now'}
          </button>
        </form>

        <p className="text-center text-gray-500 mt-10">
          Already have an account? <button onClick={() => navigate('/login')} className="font-bold underline text-black">Login</button>
        </p>
      </div>
    </div>
  );
};
