/**
 * Main App component with routing
 */
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { useAuthStore } from './store';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { LoginPage } from './pages/auth/LoginPage';
import { DashboardPage } from './pages/DashboardPage';
import { CasesPage } from './pages/CasesPage';
import { CaseDetailPage } from './pages/CaseDetailPage';
import { CaseCreatePage } from './pages/CaseCreatePage';
import { FinancialPage } from './pages/FinancialPage';
import { PermissionsPage } from './pages/PermissionsPage';
import { DocumentsPage } from './pages/DocumentsPage';
import { NotificationsPage } from './pages/NotificationsPage';
import { MobileTasksPage } from './pages/MobileTasksPage';
import { RegionalDashboardPage } from './pages/RegionalDashboardPage';
import { FreelancerSignup } from './pages/auth/FreelancerSignup';
import { WaitingRoom } from './pages/auth/WaitingRoom';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />;
};

const RoleBasedRedirect = ({ children }: { children: React.ReactNode }) => {
  const { permissions } = useAuthStore();
  
  // Logic: FREELANCER -> /mobile-tasks, OPERATIONS -> /regional-dashboard
  if (permissions?.role === 'FREELANCER') {
    return <Navigate to="/mobile-tasks" replace />;
  }
  if (permissions?.role === 'OPERATIONS') {
    return <Navigate to="/regional-dashboard" replace />;
  }
  
  return <>{children}</>;
};

const Layout = ({ children }: { children: React.ReactNode }) => {
  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-y-auto">{children}</main>
      </div>
    </div>
  );
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/freelancer-signup" element={<FreelancerSignup />} />
          <Route path="/waiting-room" element={<WaitingRoom />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Layout>
                  <RoleBasedRedirect>
                    <DashboardPage />
                  </RoleBasedRedirect>
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/mobile-tasks"
            element={
              <ProtectedRoute>
                <MobileTasksPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/regional-dashboard"
            element={
              <ProtectedRoute>
                <Layout>
                  <RegionalDashboardPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/cases"
            element={
              <ProtectedRoute>
                <Layout>
                  <CasesPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/cases/new"
            element={
              <ProtectedRoute>
                <Layout>
                  <CaseCreatePage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/cases/:id"
            element={
              <ProtectedRoute>
                <Layout>
                  <CaseDetailPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/financial"
            element={
              <ProtectedRoute>
                <Layout>
                  <FinancialPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/permissions"
            element={
              <ProtectedRoute>
                <Layout>
                  <PermissionsPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/documents"
            element={
              <ProtectedRoute>
                <Layout>
                  <DocumentsPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/notifications"
            element={
              <ProtectedRoute>
                <Layout>
                  <NotificationsPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/analytics"
            element={
              <ProtectedRoute>
                <Layout>
                  <DashboardPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
}

export default App;
