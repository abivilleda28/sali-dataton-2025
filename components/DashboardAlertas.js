'use client';
import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

const humanize = (str) => {
  return str.replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2');
};

export default function DashboardAlertas() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/api/dashboard-stats`)
      .then(res => res.json())
      .then(data => {
        setStats(data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Error:', err);
        setStats({
          alertas_por_institucion: [
            { institucion: 'Ejemplo 1', count: 10 },
            { institucion: 'Ejemplo 2', count: 15 }
          ],
          tipos_anomalias: [
            { tipo: 'Tipo A', count: 8 },
            { tipo: 'Tipo B', count: 12 }
          ]
        });
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div className="text-center py-10">Cargando datos...</div>;
  }

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d'];

  const pieData = stats.tipos_anomalias.map(item => ({
    name: humanize(item.tipo || 'Desconocido'),
    value: item.count
  }));

  return (
    <div className="space-y-8">
      <div className="bg-white p-6 rounded-lg shadow-lg">
        <h3 className="text-2xl font-bold mb-6 text-gray-800">Alertas por Institución</h3>
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={stats.alertas_por_institucion}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis 
              dataKey="institucion" 
              angle={-35}
              textAnchor="end"
              height={70}
              fontSize={12}
              interval="preserveStartEnd"
              tick={{ fill: '#374151' }}
            />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="count" fill="#3b82f6" name="Cantidad de Alertas" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-lg">
        <h3 className="text-2xl font-bold mb-6 text-gray-800">Tipos de Anomalías</h3>
        <ResponsiveContainer width="100%" height={340}>
          <PieChart>
            <Pie
              data={pieData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              outerRadius={100}
              fill="#8884d8"
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
