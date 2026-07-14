import type { Metadata } from "next";
import Providers from "./providers";
import Navbar from "../components/Navbar";
import "./globals.css";

export const metadata: Metadata = {
  title: "CodeSage AI - Advanced Code Reviews",
  description: "AI-Powered code reviews and security scanning utilizing local LLMs",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased min-h-screen flex flex-col">
        <Providers>
          <Navbar />
          <main className="flex-1 w-full max-w-7xl mx-auto px-4 py-8">
            {children}
          </main>
        </Providers>
      </body>
    </html>
  );
}
