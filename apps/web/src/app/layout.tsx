import type { Metadata } from "next";
import Link from "next/link";

import { Providers } from "./providers";
import "./globals.css";

export const metadata: Metadata = { title: "Video Studio" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-gray-50">
        <nav className="border-b bg-white px-8 py-3 text-sm flex gap-6">
          <span className="font-semibold">Video Studio</span>
          <Link href="/projects">Projects</Link>
        </nav>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
