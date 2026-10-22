import type { Metadata, Viewport } from "next";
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

export const viewport: Viewport = {
  colorScheme: "light",
  themeColor: "#f8fafc",
};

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
  other: {
    "color-scheme": "light",
    "darkreader-lock": "true",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${inter.variable} ${jetbrainsMono.variable} font-sans bg-slate-50 text-slate-900 antialiased selection:bg-blue-100 selection:text-blue-900`}
      >
        {children}
      </body>
    </html>
  );
}
