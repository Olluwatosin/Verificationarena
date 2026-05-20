/**
 * Login page
 */
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLogin } from '../../api/hooks';
import { useAuthStore } from '../../store';

export const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  
  const navigate = useNavigate();
  const login = useLogin();
  const { setUser, setPermissions } = useAuthStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    try {
      // Use username and password (NOT email)
      const tokens = await login.mutateAsync({ username, password });
      
      // Tokens are now saved in the hook's onSuccess

      // Fetch user and permissions using the new token key
      const userResponse = await fetch('http://localhost:8000/api/v1/auth/users/me/', {
        headers: { Authorization: `Bearer ${tokens.access}` },
      });
      const user = await userResponse.json();
      setUser(user);

      try {
        const permResponse = await fetch('http://localhost:8000/api/v1/permissions/permissions/my_permissions/', {
          headers: { Authorization: `Bearer ${tokens.access}` },
        });
        const permissions = await permResponse.json();
        setPermissions(permissions);
      } catch {
        setPermissions(null);
      }

      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="bg-white p-8 rounded-lg shadow-lg w-full max-w-md">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">VeriFlow Login</h1>
        
        {error && (
          <div className="bg-red-50 text-red-600 p-3 rounded-lg mb-4 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Username
            </label>
            <input
              type="text"
              name="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password
            </label>
            <input
              type="password"
              name="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <button
            type="submit"
            disabled={login.isPending}
            className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
          >
            {login.isPending ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div className="mt-6 text-sm text-gray-600">
          <p>Test credentials:</p>
          <p className="font-mono">user1_1 / password123</p>
          <div className="mt-4 pt-4 border-t border-gray-100">
            <p className="mb-2">New freelancer?</p>
            <button
              onClick={() => navigate('/freelancer-signup')}
              className="text-blue-600 font-bold hover:underline"
            >
              Sign up as a Verification Agent
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
