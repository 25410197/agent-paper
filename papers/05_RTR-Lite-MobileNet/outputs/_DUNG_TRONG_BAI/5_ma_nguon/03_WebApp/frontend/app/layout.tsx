import './globals.css';

export const metadata = {
  title: 'Chẩn đoán bệnh lá cây — ChiliEdgeNet',
  description: 'Demo phân loại bệnh lá cây bằng mô hình ChiliEdgeNet',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body className="min-h-screen bg-gradient-to-b from-emerald-50 to-slate-100 font-sans text-slate-800">
        {children}
      </body>
    </html>
  );
}
