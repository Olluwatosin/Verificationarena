// src/store/authStore.ts — Zustand store for authentication state

import { create } from 'zustand';

interface User {
  id: string;
  email: string;
  username: string;
  company_id: string | null;
}

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  
  // Sets user and authentication state after successful login
  setUser: (user: User) => void;
  
  // Clears user state and removes tokens from localStorage on logout
  logout: () => void;
}

/**
 * useAuthStore
 * 
 * Global authentication state management using Zustand.
 * Handles user session, login/logout actions, and token storage.
 */
const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  
  setUser: (user: User) => set({ user, isAuthenticated: true }),
  
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ user: null, isAuthenticated: false });
  },
}));

export default useAuthStore;
