'use client';
import { useState, useEffect } from 'react';

const basePath = process.env.NEXT_PUBLIC_BASE_PATH || '';

export default function Carousel() {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isClient, setIsClient] = useState(false);

  useEffect(() => {
    setIsClient(true);
  }, []);

  const slides = [
    {
      title: '1. Extracción y Transformación de Datos (ETL)',
      description: 'Proceso automatizado de extracción de datos desde diversas fuentes, limpieza y normalización para su análisis.',
      image: `${basePath}/images/database.png`,
      bgColor: 'bg-blue-600'
    },
    {
      title: '2. Modelo de Inteligencia Artificial',
      description: 'Algoritmos de machine learning entrenados para detectar patrones anómalos y comportamientos sospechosos.',
      image: `${basePath}/images/redes-neuronales.jpg`,
      bgColor: 'bg-purple-600'
    },
    {
      title: '3. Análisis de Grafos y Relaciones',
      description: 'Visualización de conexiones entre entidades para identificar redes de corrupción y conflictos de interés.',
      image: `${basePath}/images/cerebro-conexiones.jpg`,
      bgColor: 'bg-indigo-600'
    },
    {
      title: '¿Por qué se creó SALI?',
      description: 'SALI surge de la necesidad de fortalecer la transparencia y combatir la corrupción en el sector público. Las declaraciones patrimoniales contienen información crucial, pero su análisis manual es ineficiente. SALI automatiza este proceso, permitiendo detectar inconsistencias y patrones sospechosos que podrían pasar desapercibidos.',
      bgColor: 'bg-blue-700',
      isText: true
    },
    {
      title: '¿Para qué sirve?',
      description: 'SALI permite a las autoridades y ciudadanos identificar de manera rápida y precisa posibles actos de corrupción, enriquecimiento ilícito y conflictos de interés. El sistema analiza millones de registros en segundos, priorizando casos que requieren investigación profunda y optimizando los recursos de fiscalización.',
      bgColor: 'bg-green-700',
      isText: true
    },
    {
      title: 'Beneficios clave',
      description: 'Detección temprana de anomalías, análisis masivo de datos en tiempo real, reducción de sesgo humano, priorización inteligente de casos críticos, trazabilidad completa de cambios patrimoniales y generación automática de reportes para investigación.',
      bgColor: 'bg-teal-700',
      isText: true
    }
  ];

  const nextSlide = () => {
    setCurrentIndex((prevIndex) => (prevIndex + 1) % slides.length);
  };

  const prevSlide = () => {
    setCurrentIndex((prevIndex) => (prevIndex - 1 + slides.length) % slides.length);
  };

  if (!isClient) {
    return null;
  }

  return (
    <div className="relative w-full max-w-5xl mx-auto">
      <div className="overflow-hidden rounded-lg shadow-2xl">
        <div 
          className="flex transition-transform duration-500 ease-in-out"
          style={{ transform: `translateX(-${currentIndex * 100}%)` }}
        >
          {slides.map((slide, index) => (
            <div key={index} className="w-full flex-shrink-0">
              <div className={`${slide.bgColor} text-white p-12 min-h-[500px] flex flex-col justify-center`}>
                <h3 className="text-3xl font-bold mb-6">{slide.title}</h3>
                <p className="text-lg mb-8 leading-relaxed" style={{ textAlign: 'justify' }}>
                  {slide.description}
                </p>
                {!slide.isText && slide.image && (
                  <div className="flex justify-center">
                    <img 
                      src={slide.image} 
                      alt={slide.title}
                      className="max-h-64 object-contain rounded-lg shadow-lg"
                    />
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Navigation Buttons */}
      <button
        onClick={prevSlide}
        className="absolute left-4 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white text-gray-800 p-3 rounded-full shadow-lg transition-all"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
      </button>
      <button
        onClick={nextSlide}
        className="absolute right-4 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white text-gray-800 p-3 rounded-full shadow-lg transition-all"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
        </svg>
      </button>

      {/* Indicators */}
      <div className="flex justify-center mt-4 gap-2">
        {slides.map((_, index) => (
          <button
            key={index}
            onClick={() => setCurrentIndex(index)}
            className={`h-3 rounded-full transition-all ${
              index === currentIndex ? 'bg-blue-600 w-8' : 'bg-gray-300 w-3'
            }`}
          />
        ))}
      </div>
    </div>
  );
}
