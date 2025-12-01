import { Montserrat } from 'next/font/google'
import './globals.css'

const montserrat = Montserrat({ subsets: ['latin'] })

export const metadata = {
  title: 'SALI - Sistema de Análisis de Alertas',
  description: 'Dashboard de análisis de declaraciones patrimoniales',
}

export default function RootLayout({ children }) {
  return (
    <html lang="es">
      <body className={montserrat.className}>
        <nav className="bg-blue-900 text-white p-4 shadow-lg">
          <div className="container mx-auto flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <img src="/images/sal.png" alt="SALI Logo" className="h-12 w-12" />
              <h1 className="text-2xl font-bold">SALI</h1>
            </div>
            <p className="text-sm">Sistema de Análisis de Alertas</p>
          </div>
        </nav>
        {children}
      </body>
    </html>
  )
}
