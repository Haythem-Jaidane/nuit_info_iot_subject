import type { Metadata } from "next";
import { Instrument_Sans, Sora } from "next/font/google";
import "leaflet/dist/leaflet.css";
import "./globals.css";

const sora = Sora({
  subsets: ["latin"],
  variable: "--font-sora",
  display: "swap",
});

const instrument = Instrument_Sans({
  subsets: ["latin"],
  variable: "--font-instrument",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Universe Digital Twin · Humanity, 2006 to 2046",
  description:
    "A fictional observatory tracking eight pioneers across Earth, orbit, the Moon, Mars and deep space, and replaying forty years of milestones month by month.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${sora.variable} ${instrument.variable}`}>
      <body>{children}</body>
    </html>
  );
}
