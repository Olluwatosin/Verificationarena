// src/pages/Home.tsx — Landing page for VeriFlow

/**
 * Home
 * 
 * Landing page component.
 * Displays welcome message and basic navigation.
 */
const Home = () => {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Welcome to VeriFlow
        </h1>
        <p className="text-lg text-gray-600">
          Multi-tenant verification case management system
        </p>
      </div>
    </div>
  );
};

export default Home;
