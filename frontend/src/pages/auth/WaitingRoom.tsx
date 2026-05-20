import React from 'react';
import { useNavigate } from 'react-router-dom';

export const WaitingRoom = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-white flex flex-col items-center justify-center p-6 text-center">
      <div className="w-full max-w-md space-y-8">
        <div className="bg-black p-10 shadow-2xl">
          <h1 className="text-4xl font-black text-white mb-6 uppercase tracking-tighter">
            Account Pending Approval
          </h1>
          <p className="text-2xl text-gray-300 font-medium">
            Our Regional Manager will contact you shortly to complete your onboarding.
          </p>
        </div>

        <button
          onClick={() => navigate('/login')}
          className="w-full h-20 bg-white border-8 border-black text-black text-2xl font-black uppercase tracking-widest hover:bg-black hover:text-white transition-all"
        >
          Back to Login
        </button>
      </div>
    </div>
  );
};
