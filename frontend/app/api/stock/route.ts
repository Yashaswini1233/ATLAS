import { NextRequest, NextResponse } from "next/server";

const names: Record<string, string> = {
  AAPL: "Apple Inc.", MSFT: "Microsoft Corporation", NVDA: "NVIDIA Corporation",
  AMZN: "Amazon.com, Inc.", GOOGL: "Alphabet Inc.", TSLA: "Tesla, Inc.", META: "Meta Platforms, Inc.", JPM: "JPMorgan Chase & Co.",
};

function fallback(symbol: string) {
  const seed = symbol.split("").reduce((total, char) => total + char.charCodeAt(0), 0);
  const start = 90 + (seed % 160);
  const now = Date.now();
  const points = Array.from({ length: 30 }, (_, index) => ({
    time: now - (29 - index) * 86400000,
    close: Number((start + Math.sin((index + seed) / 3) * 5 + index * .38 + Math.cos(index / 2) * 2).toFixed(2)),
  }));
  const price = points.at(-1)!.close;
  const previous = points.at(-2)!.close;
  const change = price - previous;
  return { symbol, name: names[symbol] ?? symbol, price, change, changePercent: (change / previous) * 100, currency: "USD", points, updatedAt: new Date().toISOString(), source: "ATLAS demo dataset", isDemo: true };
}

export async function GET(request: NextRequest) {
  const symbol = (request.nextUrl.searchParams.get("symbol") ?? "AAPL").trim().toUpperCase().replace(/[^A-Z.-]/g, "").slice(0, 10);
  if (!symbol) return NextResponse.json({ error: "A valid ticker is required." }, { status: 400 });
  try {
    const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?range=1mo&interval=1d`;
    const response = await fetch(url, { headers: { "User-Agent": "ATLAS-Education/1.0" }, next: { revalidate: 300 } });
    if (!response.ok) throw new Error("Market feed unavailable");
    const payload = await response.json();
    const result = payload?.chart?.result?.[0];
    if (!result) throw new Error("Ticker not found");
    const timestamps: number[] = result.timestamp ?? [];
    const closes: Array<number | null> = result.indicators?.quote?.[0]?.close ?? [];
    const points = timestamps.map((time, index) => closes[index] == null ? null : ({ time: time * 1000, close: closes[index] as number })).filter(Boolean);
    const meta = result.meta;
    const price = Number(meta.regularMarketPrice ?? points.at(-1)?.close ?? 0);
    const previous = Number(meta.chartPreviousClose ?? meta.previousClose ?? points.at(-2)?.close ?? price);
    const change = price - previous;
    return NextResponse.json({ symbol, name: meta.longName ?? meta.shortName ?? names[symbol] ?? symbol, price, change, changePercent: previous ? (change / previous) * 100 : 0, currency: meta.currency ?? "USD", points, updatedAt: new Date((meta.regularMarketTime ?? Date.now() / 1000) * 1000).toISOString(), source: "Yahoo Finance", isDemo: false });
  } catch {
    return NextResponse.json(fallback(symbol));
  }
}
