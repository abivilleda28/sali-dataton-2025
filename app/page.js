'use client';
import { useState } from 'react';
import Carousel from '../components/Carousel';
import DashboardAlertas from '../components/DashboardAlertas';
import DashboardAllDatabases from '../components/DashboardAllDatabases';

const basePath = process.env.NEXT_PUBLIC_BASE_PATH || '';

export default function Home() {
  const [activeTab, setActiveTab] = useState('all');

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100">
      {/* Hero Section */}
      <section className="relative bg-blue-900 text-white overflow-hidden" style={{ height: '400px' }}>
        <div className="absolute inset-0">
          <img 
            src={`${basePath}/images/tortilla.png`} 
            alt="Background" 
            style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: 0.3 }}
          />
        </div>
        <div className="relative container mx-auto px-4 py-20 text-center">
          <h1 className="text-5xl font-bold mb-4">Sistema SALI</h1>
          <p className="text-xl mb-6">Análisis Inteligente de Declaraciones Patrimoniales</p>
          <p className="text-lg max-w-2xl mx-auto">
            Identificación automática de anomalías y patrones sospechosos en declaraciones 
            de servidores públicos mediante inteligencia artificial
          </p>
        </div>
      </section>

      {/* Carousel */}
      <section className="container mx-auto px-4 py-12">
        <Carousel />
      </section>

      {/* Dashboard Section */}
      <section className="container mx-auto px-4 py-12">
        <h2 className="text-4xl font-bold text-center mb-10 text-gray-800">
          Análisis de Datos
        </h2>
        
        {/* Tabs */}
        <div className="flex justify-center gap-6 mb-10">
          <button
            onClick={() => setActiveTab('all')}
            className={`px-7 py-3 rounded-2xl font-semibold text-lg transition-all duration-200 transform hover:scale-[1.03] ${
              activeTab === 'all'
                ? 'bg-blue-600 text-white shadow-lg ring-2 ring-blue-400 ring-offset-2'
                : 'bg-white text-gray-700 shadow-md hover:shadow-lg'
            }`}
          >
            Todas las Bases de Datos
          </button>
          <button
            onClick={() => setActiveTab('alertas')}
            className={`px-7 py-3 rounded-2xl font-semibold text-lg transition-all duration-200 transform hover:scale-[1.03] ${
              activeTab === 'alertas'
                ? 'bg-blue-600 text-white shadow-lg ring-2 ring-blue-400 ring-offset-2'
                : 'bg-white text-gray-700 shadow-md hover:shadow-lg'
            }`}
          >
            Alertas Vehículos
          </button>
        </div>

        {/* Dashboard Content */}
        {activeTab === 'all' ? <DashboardAllDatabases /> : <DashboardAlertas />}
      </section>
    </main>
  );
}
