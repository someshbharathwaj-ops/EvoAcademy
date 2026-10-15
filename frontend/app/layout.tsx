import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "EvoAcademy — Evidence-Grounded Evolutionary Algorithms Mentor",
  description:
    "An academic mentor specialized in Evolutionary Algorithms, Metaheuristic Optimization, and Natural Computing, grounded in verified academic literature.",
  keywords: [
    "Evolutionary Algorithms",
    "Genetic Algorithms",
    "Evolution Strategies",
    "Differential Evolution",
    "NSGA-II",
    "Academic Mentor",
    "Optimization",
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${inter.variable} ${jetbrainsMono.variable} font-sans bg-slate-950 text-slate-100 antialiased selection:bg-slate-700 selection:text-white`}
      >
        {children}
      </body>
    </html>
  );
}
