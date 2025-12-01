'use client';
import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line } from 'recharts';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';
const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d', '#ffc658', '#ff7c7c'];

const humanize = (str) => {
  if (!str) return '';
  return str.replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2');
};

export default function DashboardAllDatabases() {
  const [databases, setDatabases] = useState([]);
  const [selectedDb, setSelectedDb] = useState('');
  const [chartsData, setChartsData] = useState([]);
  const [anomalies, setAnomalies] = useState({});
  const [stats, setStats] = useState({});
  const [chartMode, setChartMode] = useState('bar');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/api/database-names`)
      .then(res => res.json())
      .then(data => {
        setDatabases(data.databases || []);
        if (data.databases && data.databases.length > 0) {
          setSelectedDb(data.databases[0]);
        }
      })
      .catch(err => console.error('Error fetching databases:', err));
  }, []);

  useEffect(() => {
    if (!selectedDb) return;

    setLoading(true);
    Promise.all([
      fetch(`${API_BASE}/api/database/${selectedDb}/charts`).then(r => r.json()),
      fetch(`${API_BASE}/api/database/${selectedDb}/anomalies`).then(r => r.json()),
      fetch(`${API_BASE}/api/database/${selectedDb}/stats`).then(r => r.json())
    ])
      .then(([charts, anom, st]) => {
        setChartsData(charts.charts || []);
        setAnomalies(anom.anomalies || {});
        setStats(st || {});
        setLoading(false);
      })
      .catch(err => {
        console.error('Error:', err);
        setLoading(false);
      });
  }, [selectedDb]);

  const formatChartData = (chart) => {
    if (!chart || !chart.data) return [];
    
    return chart.data.map(item => {
      const formatted = {};
      Object.keys(item).forEach(key => {
        formatted[humanize(key)] = item[key];
      });
      return formatted;
    });
  };

  if (loading) {
    return <div className="text-center py-10 text-xl">Cargando datos...</div>;
  }

  return (
    <div className="space-y-8">
      {/* Database Selector */}
      <div className="flex gap-4 justify-center flex-wrap">
        {databases.map(db => (
          <button
            key={db}
            onClick={() => setSelectedDb(db)}
            className={`px-7 py-3 rounded-2xl font-semibold text-lg transition-all duration-200 transform hover:scale-[1.03] ${
              selectedDb === db
                ? 'bg-green-600 text-white shadow-lg ring-2 ring-green-400 ring-offset-2'
                : 'bg-white text-gray-700 shadow-md hover:shadow-lg'
            }`}
          >
            {humanize(db)}
          </button>
        ))}
      </div>

      {/* Chart Mode Toggle */}
      <div className="flex gap-6 justify-center">
        <button
          onClick={() => setChartMode('bar')}
          className={`px-7 py-3 rounded-2xl font-semibold text-lg transition-all duration-200 transform hover:scale-[1.03] ${
            chartMode === 'bar'
              ? 'bg-blue-600 text-white shadow-lg ring-2 ring-blue-400 ring-offset-2'
              : 'bg-white text-gray-700 shadow-md hover:shadow-lg'
          }`}
        >
          Gráfico de Barras
        </button>
        <button
          onClick={() => setChartMode('pie')}
          className={`px-7 py-3 rounded-2xl font-semibold text-lg transition-all duration-200 transform hover:scale-[1.03] ${
            chartMode === 'pie'
              ? 'bg-blue-600 text-white shadow-lg ring-2 ring-blue-400 ring-offset-2'
              : 'bg-white text-gray-700 shadow-md hover:shadow-lg'
          }`}
        >
          Gráfico de Pastel
        </button>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {chartsData.map((chart, idx) => {
          const formattedData = formatChartData(chart);
          const dataKeys = formattedData.length > 0 ? Object.keys(formattedData[0]).filter(k => typeof formattedData[0][k] === 'number') : [];

          return (
            <div key={idx} className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-xl font-bold mb-4 text-gray-800">{humanize(chart.table)}</h3>
              <ResponsiveContainer width="100%" height={340}>
                {chartMode === 'bar' ? (
                  <BarChart data={formattedData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey={Object.keys(formattedData[0] || {})[0] || 'name'}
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
                    {dataKeys.map((key, i) => (
                      <Bar key={key} dataKey={key} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </BarChart>
                ) : (
                  <PieChart>
                    <Pie
                      data={formattedData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey={dataKeys[0] || 'value'}
                      nameKey={Object.keys(formattedData[0] || {})[0] || 'name'}
                    >
                      {formattedData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                )}
              </ResponsiveContainer>
            </div>
          );
        })}
      </div>

      {/* Timeline Charts */}
      {chartsData.filter(c => c.timeline_data).map((chart, idx) => (
        <div key={`timeline-${idx}`} className="bg-white p-6 rounded-lg shadow-lg">
          <h3 className="text-xl font-bold mb-4 text-gray-800">
            Evolución Temporal - {humanize(chart.table)}
          </h3>
          <ResponsiveContainer width="100%" height={340}>
            <LineChart data={chart.timeline_data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="period"
                angle={-35}
                textAnchor="end"
                height={70}
                fontSize={12}
              />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="count" stroke="#8884d8" strokeWidth={2} name="Registros" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      ))}

      {/* Anomalies Section */}
      <div className="bg-white p-8 rounded-lg shadow-lg mt-16">
        <h3 className="text-3xl font-bold mb-8 text-gray-800">Anomalías Detectadas</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Object.entries(anomalies).map(([table, data]) => (
            <div key={table} className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow">
              <h4 className="text-xl font-semibold mb-3 text-blue-600">{humanize(table)}</h4>
              <p className="text-3xl font-bold text-gray-800">{data.anomaly_count}</p>
              <p className="text-sm text-gray-600 mt-2">
                {data.anomaly_percentage?.toFixed(2)}% del total
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
