/**
 * MobileTasksPage - Simple guided view for Freelancers
 */
import React, { useState } from 'react';
import { useCases } from '../api/hooks';
import { Camera, MapPin, Send, ArrowLeft, CheckCircle2 } from 'lucide-react';

export const MobileTasksPage = () => {
  const { data: myCases, isLoading } = useCases({ 
    status: 'ASSIGNED',
    ordering: '-created_at' 
  });

  const [selectedCase, setSelectedCase] = useState<any>(null);
  const [step, setStep] = useState(1);

  if (isLoading) return <div className="p-10 text-center text-2xl font-black">LOADING...</div>;

  if (selectedCase) {
    return (
      <div className="min-h-screen bg-white flex flex-col">
        {/* Header */}
        <div className="bg-black text-white p-6 flex items-center space-x-4 shadow-lg">
          <button onClick={() => { setSelectedCase(null); setStep(1); }}>
            <ArrowLeft className="w-10 h-10" />
          </button>
          <div className="flex-1">
            <h1 className="text-2xl font-black uppercase truncate">{selectedCase.subject_name}</h1>
            <p className="text-sm font-bold text-gray-400">{selectedCase.case_id}</p>
          </div>
        </div>

        {/* Messaging Area / Task Steps */}
        <div className="flex-1 p-6 space-y-8 overflow-y-auto">
          {/* Step 1: Start */}
          <div className={`space-y-4 ${step > 1 ? 'opacity-50' : ''}`}>
            <div className="flex items-start space-x-3">
              <div className="bg-gray-200 rounded-2xl p-4 max-w-[80%]">
                <p className="text-xl font-bold">Hello! Ready to start this verification?</p>
              </div>
            </div>
            {step === 1 && (
              <button 
                onClick={() => setStep(2)}
                className="w-full h-24 bg-blue-600 text-white text-3xl font-black uppercase rounded-2xl shadow-xl active:scale-95 transition-transform flex items-center justify-center space-x-3"
              >
                <span>START VERIFICATION</span>
              </button>
            )}
            {step > 1 && (
              <div className="flex justify-end">
                <div className="bg-blue-600 text-white rounded-2xl p-4 max-w-[80%]">
                  <p className="text-xl font-bold">I'm starting now!</p>
                </div>
              </div>
            )}
          </div>

          {/* Step 2: Photo */}
          {step >= 2 && (
            <div className={`space-y-4 ${step > 2 ? 'opacity-50' : ''}`}>
              <div className="flex items-start space-x-3">
                <div className="bg-gray-200 rounded-2xl p-4 max-w-[80%]">
                  <p className="text-xl font-bold">Great. Please take a clear photo of the location/document.</p>
                </div>
              </div>
              {step === 2 && (
                <button 
                  onClick={() => setStep(3)}
                  className="w-full h-32 bg-green-600 text-white text-3xl font-black uppercase rounded-2xl shadow-xl active:scale-95 transition-transform flex flex-col items-center justify-center"
                >
                  <Camera className="w-12 h-12 mb-2" />
                  <span>TAKE PHOTO</span>
                </button>
              )}
              {step > 2 && (
                <div className="flex justify-end">
                  <div className="bg-blue-600 text-white rounded-2xl p-4 max-w-[80%] text-center">
                    <p className="text-xl font-bold">Photo Captured!</p>
                    <div className="w-full h-20 bg-blue-500 rounded-lg mt-2 flex items-center justify-center">
                      <CheckCircle2 className="w-10 h-10" />
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Step 3: GPS */}
          {step >= 3 && (
            <div className={`space-y-4 ${step > 3 ? 'opacity-50' : ''}`}>
              <div className="flex items-start space-x-3">
                <div className="bg-gray-200 rounded-2xl p-4 max-w-[80%]">
                  <p className="text-xl font-bold">Last step: Send your current GPS location.</p>
                </div>
              </div>
              {step === 3 && (
                <button 
                  onClick={() => setStep(4)}
                  className="w-full h-24 bg-orange-600 text-white text-3xl font-black uppercase rounded-2xl shadow-xl active:scale-95 transition-transform flex items-center justify-center space-x-3"
                >
                  <MapPin className="w-10 h-10" />
                  <span>SUBMIT GPS DATA</span>
                </button>
              )}
              {step > 3 && (
                <div className="flex justify-end">
                  <div className="bg-blue-600 text-white rounded-2xl p-4 max-w-[80%]">
                    <p className="text-xl font-bold">Location Sent!</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Final Step: Done */}
          {step === 4 && (
            <div className="text-center py-10 space-y-6">
              <div className="bg-green-100 p-8 rounded-full inline-block">
                <Send className="w-20 h-20 text-green-600" />
              </div>
              <h2 className="text-4xl font-black uppercase">All Done!</h2>
              <p className="text-xl font-bold text-gray-600">Your verification has been submitted for review.</p>
              <button 
                onClick={() => { setSelectedCase(null); setStep(1); }}
                className="w-full h-20 bg-black text-white text-2xl font-black uppercase rounded-2xl"
              >
                BACK TO TASKS
              </button>
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Messaging-style Header */}
      <div className="bg-black text-white p-6 shadow-md">
        <h1 className="text-3xl font-black uppercase tracking-tight">VeriFlow Tasks</h1>
      </div>
      
      <div className="flex-1 p-4 space-y-4">
        {myCases?.results.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-10 space-y-4">
            <div className="w-24 h-24 bg-gray-200 rounded-full flex items-center justify-center">
              <CheckCircle2 className="w-12 h-12 text-gray-400" />
            </div>
            <p className="text-2xl font-bold text-gray-500">No tasks for you right now. Check back later!</p>
          </div>
        ) : (
          <div className="space-y-4">
            <p className="text-lg font-bold text-gray-500 uppercase tracking-widest px-2">Assigned to you</p>
            {myCases?.results.map(c => (
              <button 
                key={c.id} 
                onClick={() => setSelectedCase(c)}
                className="w-full bg-white p-6 rounded-3xl shadow-lg border-4 border-transparent active:border-black transition-all flex items-center justify-between text-left group"
              >
                <div className="flex-1 mr-4">
                  <p className="text-2xl font-black text-black uppercase mb-1">{c.subject_name}</p>
                  <div className="flex items-center space-x-2">
                    <span className="px-3 py-1 bg-blue-100 text-blue-800 text-xs font-black rounded-full uppercase">
                      {c.case_id}
                    </span>
                    <span className="text-sm font-bold text-gray-500">
                      {c.address?.city || 'Main Street'}
                    </span>
                  </div>
                </div>
                <div className="bg-black rounded-full p-3 group-active:translate-x-2 transition-transform">
                  <Send className="w-6 h-6 text-white" />
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Simplified Mobile-First Nav (Mock) */}
      <div className="bg-white border-t-8 border-black p-4 flex justify-around">
        <button className="flex flex-col items-center">
          <div className="w-12 h-12 bg-black rounded-2xl flex items-center justify-center mb-1">
            <Send className="w-6 h-6 text-white" />
          </div>
          <span className="text-xs font-black uppercase">Tasks</span>
        </button>
        <button className="flex flex-col items-center opacity-30">
          <div className="w-12 h-12 bg-gray-300 rounded-2xl flex items-center justify-center mb-1">
            <CheckCircle2 className="w-6 h-6 text-black" />
          </div>
          <span className="text-xs font-black uppercase">History</span>
        </button>
      </div>
    </div>
  );
};
