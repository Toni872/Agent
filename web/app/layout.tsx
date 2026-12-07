import type { Metadata } from "next";
import { Lato } from "next/font/google";
import "./globals.css";

const lato = Lato({
  variable: "--font-lato",
  subsets: ["latin"],
  weight: ["400", "700", "900"],
});

export const metadata: Metadata = {
  title: "Asistente de admisiones · Inspectium Oposiciones (demo privada)",
  description:
    "Demo privada de Script9 con información pública de Inspectium Oposiciones para probar el proceso de admisiones y cualificación.",
  robots: { index: false, follow: false },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body className={`${lato.variable} antialiased`}>{children}</body>
    </html>
  );
}
