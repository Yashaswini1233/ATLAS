"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";

type Screen = "home" | "learn" | "path" | "market" | "stock" | "research";
type Point = { time: number; close: number };
type StockData = {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  currency: string;
  points: Point[];
  updatedAt: string;
  source: string;
  isDemo: boolean;
};
type Citation = { title: string; source: string; url: string };
type Message = {
  from: "atlas" | "user";
  text: string;
  citations?: Citation[];
  grounded?: boolean;
  responseMode?: "gemini" | "retrieval" | "safety";
  serviceNotice?: string | null;
};
type LearnerProfile = {
  mastery: Record<string, number>;
  attempts: Record<string, number>;
};
type LearningRecommendation = {
  next_concept_id: string | null;
  next_concept_title: string | null;
  reason: string;
  weak_topics: string[];
  ready_concepts: string[];
  mastered_count: number;
  total_concepts: number;
  overall_mastery: number;
};

type ResearchMetric = { key: string; label: string; value: number | null; unit: string; period: string | null; filed: string | null };
type ResearchSnapshot = {
  symbol: string;
  company_name: string;
  available: boolean;
  source: string;
  source_url: string;
  fetched_at: string;
  metrics: ResearchMetric[];
  notice: string | null;
};
type ResearchIntelligence = {
  symbol: string;
  company_name: string;
  derived_metrics: { key: string; label: string; value: number | null; unit: string; explanation: string }[];
  quality: { completeness_percent: number; status: "ready" | "partial"; warnings: string[] };
  primary_source_url: string;
};

const ATLAS_API = process.env.NEXT_PUBLIC_ATLAS_API_URL ?? "http://127.0.0.1:8000";
const FRESH_CHAT: Message[] = [{
  from: "atlas",
  text: "Ask me anything about stocks, companies, markets, trading concepts, financial statements, valuation, or investment risk. I’ll keep it beginner-friendly and use trusted sources when facts need verification.",
}];

const stocks = [
  { symbol: "AAPL", name: "Apple", idea: "Consumer technology", accent: "#8ac4ff" },
  { symbol: "MSFT", name: "Microsoft", idea: "Software & cloud", accent: "#b8e986" },
  { symbol: "NVDA", name: "NVIDIA", idea: "AI computing", accent: "#d6b8ff" },
  { symbol: "AMZN", name: "Amazon", idea: "Commerce & cloud", accent: "#ffd58a" },
  { symbol: "GOOGL", name: "Alphabet", idea: "Search & advertising", accent: "#ffb4a8" },
  { symbol: "TSLA", name: "Tesla", idea: "Electric vehicles", accent: "#9de1d3" },
];

const companyFacts: Record<string, { description: string; earns: string; watch: string }> = {
  AAPL: { description: "Apple designs devices and digital services used around the world.", earns: "iPhone, Mac, wearables, apps and recurring services.", watch: "Product demand, services growth, margins and supply-chain risk." },
  MSFT: { description: "Microsoft builds business software, cloud infrastructure and AI products.", earns: "Cloud subscriptions, Office, Windows, gaming and enterprise software.", watch: "Cloud growth, AI spending, competition and recurring revenue." },
  NVDA: { description: "NVIDIA designs computing chips and platforms used for AI and graphics.", earns: "Data-center chips, gaming hardware, software and networking.", watch: "AI demand, customer concentration, supply and semiconductor competition." },
  AMZN: { description: "Amazon operates online commerce, cloud infrastructure and digital services.", earns: "Retail sales, AWS cloud services, advertising and subscriptions.", watch: "Retail margins, cloud growth, logistics costs and competition." },
  GOOGL: { description: "Alphabet builds search, advertising, video, cloud and AI products.", earns: "Digital advertising, cloud services, subscriptions and devices.", watch: "Ad demand, AI competition, regulation and cloud profitability." },
  TSLA: { description: "Tesla develops electric vehicles, energy products and related software.", earns: "Vehicle sales, energy storage, services and regulatory credits.", watch: "Vehicle demand, pricing, margins, manufacturing and competition." },
};

const courseModules = [
  { id: "foundation", title: "Foundations", short: "Start here" },
  { id: "business", title: "Read a Business", short: "Follow the money" },
  { id: "valuation", title: "Value & Markets", short: "Understand the numbers" },
  { id: "research", title: "Research & Portfolio", short: "Think independently" },
];

const learningCards = [
  {
    module: "foundation", id: "company", title: "A company", body: "A company is a business that creates products or services and tries to earn more than it spends.", icon: "01",
    example: "Think of a neighborhood bakery: it sells bread, pays employees and rent, and keeps what remains as profit.",
    question: "Which description best matches a company?", options: ["A place where prices are guessed", "A business that provides products or services", "A guaranteed way to make money"], answer: 1,
  },
  {
    module: "foundation", id: "stock", title: "A stock", body: "Stock represents ownership in a company. A share is one small unit of that ownership.", icon: "02",
    example: "Imagine a company divided into many tiny ownership pieces. Buying one share gives you one of those pieces.",
    question: "If you own one share, what do you own?", options: ["The entire company", "A small piece of the company", "A guaranteed profit"], answer: 1,
  },
  {
    module: "foundation", id: "market", title: "The stock market", body: "The stock market is where buyers and sellers trade shares of public companies.", icon: "03",
    example: "Think of it as a marketplace for ownership pieces rather than groceries or clothes.",
    question: "What is traded in the stock market?", options: ["Ownership shares", "Only company products", "Guaranteed returns"], answer: 0,
  },
  {
    module: "foundation", id: "buy-sell", title: "Buying & selling", body: "Buying means acquiring shares; selling means transferring your shares to another buyer at the market price.", icon: "04",
    example: "There must be a buyer and a seller for a trade to happen. The price is where they agree to transact.",
    question: "When you sell a share, what happens?", options: ["The company closes", "Ownership transfers to another buyer", "Its price becomes zero"], answer: 1,
  },
  {
    module: "foundation", id: "price-moves", title: "Why prices move", body: "Prices move as buyers and sellers react to company results, expectations, news, risk and the wider economy.", icon: "05",
    example: "A strong result can still be followed by a falling price if investors expected something even better.",
    question: "Why can a stock price change?", options: ["Only because of profit", "Because expectations, evidence and demand change", "It changes on a fixed schedule"], answer: 1,
  },
  {
    module: "foundation", id: "risk-basics", title: "Risk", body: "A stock can fall in value. Investing involves uncertainty, so understanding what could go wrong matters as much as possible return.", icon: "06",
    example: "A great company can still be a risky investment if expectations are unrealistic or one event hurts its business.",
    question: "What does stock risk mean?", options: ["Loss is impossible", "Outcomes can differ from what you expect", "Every stock falls every day"], answer: 1,
  },
  { module: "business", id: "revenue", title: "Revenue", icon: "01", body: "Revenue is the money a company brings in from selling products or services before expenses are subtracted.", example: "A bakery selling $10,000 of bread in a month has $10,000 of revenue, even though it still has wages, rent and ingredient costs.", question: "What does revenue measure?", options: ["Sales before expenses", "Money left after every expense", "The stock price"], answer: 0 },
  { module: "business", id: "profit", title: "Profit", icon: "02", body: "Profit is what remains after a company subtracts its costs and expenses from revenue. Revenue can rise while profit falls if costs rise faster.", example: "Sales grow from $100 to $120, but costs rise from $70 to $100. Revenue grew, while profit fell from $30 to $20.", question: "How can revenue rise while profit falls?", options: ["Costs can rise faster than revenue", "It cannot happen", "The company must issue shares"], answer: 0 },
  { module: "business", id: "margins", title: "Margins", icon: "03", body: "A margin compares profit with revenue. It helps show how much of each sales dollar remains after certain costs.", example: "A 20% net margin means roughly $20 of each $100 of revenue remained as net income for that period.", question: "What does a profit margin help you understand?", options: ["How efficiently sales turn into profit", "Tomorrow's share price", "How many shares exist"], answer: 0 },
  { module: "business", id: "balance-sheet", title: "The balance sheet", icon: "04", body: "A balance sheet is a snapshot of what a company owns, what it owes, and the shareholders' remaining equity at a point in time.", example: "Cash and equipment are assets; loans can be liabilities. Equity is the residual claim after liabilities.", question: "Which item belongs on a balance sheet?", options: ["Assets and liabilities", "Only daily stock prices", "Only future forecasts"], answer: 0 },
  { module: "business", id: "cash-flow", title: "Cash flow", icon: "05", body: "Cash flow tracks actual cash moving through operating, investing and financing activities. Accounting profit and cash flow are related but not identical.", example: "A company can report profit while waiting for customers to pay invoices, so cash generation deserves a separate look.", question: "Why examine cash flow as well as profit?", options: ["Profit and cash are not always the same", "Cash flow predicts prices perfectly", "Cash flow replaces all other statements"], answer: 0 },
  { module: "business", id: "filings", title: "10-K & 10-Q filings", icon: "06", body: "Public U.S. companies file reports with the SEC. A 10-K is annual and detailed; a 10-Q gives quarterly updates.", example: "Instead of trusting a social post about a company's debt, open its SEC filing and inspect the financial statements and risk factors.", question: "Why are SEC filings useful?", options: ["They provide primary company disclosures", "They guarantee future returns", "They contain only stock charts"], answer: 0 },
  { module: "valuation", id: "market-cap", title: "Market cap", icon: "01", body: "Market capitalization is share price multiplied by shares outstanding. It describes the market value of the company's equity and helps compare company size.", example: "A $50 share price with 1 billion shares outstanding implies a $50 billion market cap.", question: "What is market cap?", options: ["Share price × shares outstanding", "Revenue − expenses", "Cash + debt"], answer: 0 },
  { module: "valuation", id: "eps", title: "Earnings per share", icon: "02", body: "Earnings per share, or EPS, expresses earnings attributable to common shareholders on a per-share basis.", example: "If earnings grow but the share count also grows sharply, EPS may grow more slowly than total earnings.", question: "What does EPS put on a per-share basis?", options: ["Earnings", "Revenue only", "Market volume"], answer: 0 },
  { module: "valuation", id: "pe", title: "P/E ratio", icon: "03", body: "The price-to-earnings ratio compares a share's market price with earnings per share. It reflects what the market is paying relative to current earnings.", example: "Two companies can have the same price but very different P/E ratios because their earnings differ.", question: "A P/E ratio compares price with what?", options: ["Earnings per share", "Employee count", "Trading volume"], answer: 0 },
  { module: "valuation", id: "growth-value", title: "Growth vs value", icon: "04", body: "Growth and value are lenses, not guarantees. Growth investors focus on future expansion; value investors look for a price they believe is low relative to fundamentals.", example: "A fast-growing business can still disappoint if its stock price already assumes extraordinary growth.", question: "Why isn't fast growth automatically a good investment?", options: ["Expectations may already be reflected in price", "Growth always lowers revenue", "Growth makes shares disappear"], answer: 0 },
  { module: "valuation", id: "dividends", title: "Dividends", icon: "05", body: "A dividend is a distribution a company may choose to pay shareholders. Dividends are not guaranteed and can be reduced or stopped.", example: "A mature company may return some cash through dividends while another company reinvests more cash into its business.", question: "Are dividends guaranteed?", options: ["No", "Yes, for every stock", "Only when prices fall"], answer: 0 },
  { module: "valuation", id: "volatility", title: "Volatility", icon: "06", body: "Volatility describes how widely and quickly prices move. It is one dimension of risk, but it does not capture every business or valuation risk.", example: "A stock that swings 5% often is more price-volatile than one that usually moves 1%, even if both businesses face other risks.", question: "What does volatility mainly describe?", options: ["The size and frequency of price movements", "Guaranteed losses", "Company revenue"], answer: 0 },
  { module: "research", id: "diversification", title: "Diversification", icon: "01", body: "Diversification spreads exposure across investments so one company or idea does not dominate the outcome. It reduces concentration risk but cannot eliminate all risk.", example: "Owning only one airline exposes you heavily to that company's specific problems; spreading exposure changes that concentration.", question: "What risk does diversification mainly reduce?", options: ["Concentration risk", "Every possible loss", "Inflation completely"], answer: 0 },
  { module: "research", id: "business-model", title: "Business model", icon: "02", body: "Before studying ratios, understand what the company sells, who pays it, why customers choose it, and what makes the revenue repeat or disappear.", example: "A subscription company and a hardware seller may both grow, but their revenue patterns and cost structures can be very different.", question: "What should business-model research answer?", options: ["How the company creates and earns value", "Tomorrow's exact price", "Only its ticker symbol"], answer: 0 },
  { module: "research", id: "competition", title: "Competition & moat", icon: "03", body: "Competition affects pricing power and growth. A durable advantage—or moat—can come from network effects, switching costs, brand, scale or other hard-to-copy strengths.", example: "A company with many alternatives may struggle to raise prices without losing customers.", question: "Why study competitors?", options: ["To understand the durability of the business", "To guarantee the stock rises", "To calculate yesterday's price"], answer: 0 },
  { module: "research", id: "management", title: "Management & governance", icon: "04", body: "Management allocates capital and executes strategy. Governance asks whether incentives, oversight and disclosures support responsible decisions for shareholders.", example: "Compare management promises with later results instead of judging leadership only by interviews or headlines.", question: "What is a useful way to assess management?", options: ["Compare past commitments with actual outcomes", "Trust every forecast", "Ignore capital allocation"], answer: 0 },
  { module: "research", id: "risk-checklist", title: "Risk checklist", icon: "05", body: "Good research actively looks for ways your idea could be wrong: debt, competition, regulation, customer concentration, valuation, cyclicality and execution can all matter.", example: "Write the risks before deciding what you think, so the research process does not become a search for confirmation.", question: "Why write a risk checklist?", options: ["To challenge your own assumptions", "To eliminate uncertainty", "To choose the highest price"], answer: 0 },
  { module: "research", id: "thesis", title: "Build a research thesis", icon: "06", body: "A research thesis is a testable explanation of what you believe about a business, what evidence supports it, what could disprove it, and which facts you will monitor.", example: "Instead of 'I like this stock,' write what must happen in the business for your reasoning to remain valid and which evidence would change your mind.", question: "What makes a thesis useful?", options: ["It can be tested against evidence", "It guarantees a return", "It avoids discussing risks"], answer: 0 },
];

const conceptContext: Record<string, { why: string; remember: string }> = {
  company: {
    why: "A stock only makes sense after you understand the business underneath it. The company's customers, costs and products ultimately shape its financial results.",
    remember: "Start with the business, not the ticker symbol.",
  },
  stock: {
    why: "A share is not a lottery ticket or a number on a screen. It is an ownership claim whose value can change as the business and investors' expectations change.",
    remember: "Stock = ownership. Share = one unit of that ownership.",
  },
  market: {
    why: "The market connects people who want to buy and sell ownership. Understanding that exchange helps explain why prices can change every second without the company itself changing every second.",
    remember: "The market matches buyers and sellers; it does not guarantee a fair future return.",
  },
  "buy-sell": {
    why: "Every trade has two sides. Learning orders, prices and liquidity later becomes much easier once you understand that ownership is simply changing hands.",
    remember: "Buying adds ownership; selling transfers it to another buyer.",
  },
  "price-moves": {
    why: "Prices react not just to today's results but to what investors expected those results to be. That is why good news can sometimes be followed by a falling price.",
    remember: "Price moves when evidence, expectations, demand or risk changes.",
  },
  "risk-basics": {
    why: "Return is only one side of investing. Asking what can go wrong helps you avoid treating a good story as certainty and prepares you for losses that are always possible.",
    remember: "Risk is uncertainty about outcomes, not simply a red chart.",
  },
  revenue: {
    why: "Revenue shows whether customers are paying the company, but it says nothing by itself about how expensive those sales were to produce.",
    remember: "Revenue is the top line: sales before expenses.",
  },
  profit: {
    why: "A growing company can still become less profitable. Comparing sales growth with costs helps you see whether growth is actually creating economic value.",
    remember: "Profit is what remains after expenses; rising revenue does not guarantee rising profit.",
  },
  margins: {
    why: "Margins make companies of different sizes easier to compare and can reveal whether costs are improving or worsening as the business grows.",
    remember: "Margins answer: how much of each sales dollar remains after a chosen set of costs?",
  },
  "balance-sheet": {
    why: "Profit tells a story over a period; the balance sheet shows financial position at a moment in time. It helps you inspect cash, debt and resources available to the business.",
    remember: "Assets = what it owns; liabilities = what it owes; equity = the residual claim.",
  },
  "cash-flow": {
    why: "Accounting profit can include timing and non-cash effects. Cash flow helps you check whether the business is actually generating cash from its operations.",
    remember: "Profit and cash flow are related, but they are not the same thing.",
  },
  filings: {
    why: "Official filings let you move past headlines and summaries. They contain management discussion, financial statements and risks filed with a regulator.",
    remember: "10-K = annual deep dive. 10-Q = quarterly update. Read the source before trusting a summary.",
  },
  "market-cap": {
    why: "A $20 stock is not automatically cheaper than a $200 stock. Market cap incorporates the number of shares and gives a better sense of the equity's total market value.",
    remember: "Market cap = share price × shares outstanding.",
  },
  eps: {
    why: "Total profit can grow while each shareholder's slice grows more slowly if the company issues many new shares. EPS puts earnings into a per-share frame.",
    remember: "EPS asks how much earnings correspond to each weighted-average share.",
  },
  pe: {
    why: "P/E connects price with current earnings, making it useful for asking what expectations may already be embedded in a stock's valuation.",
    remember: "P/E is a comparison tool, not a buy/sell signal.",
  },
  "growth-value": {
    why: "A wonderful business can still be a disappointing investment if the price assumes too much. Growth and valuation need to be considered together.",
    remember: "Business quality and investment price are two different questions.",
  },
  dividends: {
    why: "Dividends are one way companies return cash to owners, but paying a dividend also means that cash is not being reinvested elsewhere in the business.",
    remember: "A dividend is optional and can be reduced or stopped.",
  },
  volatility: {
    why: "Large price swings affect how an investment feels and how quickly its market value changes, but a calm price does not mean the underlying business is risk-free.",
    remember: "Volatility measures price movement; risk is broader than volatility.",
  },
  diversification: {
    why: "If one company dominates your portfolio, one company-specific problem can dominate your outcome. Spreading exposure reduces that concentration.",
    remember: "Diversification reduces concentration risk; it does not eliminate market risk or guarantee gains.",
  },
  "business-model": {
    why: "Ratios are easier to interpret once you know who pays the company, what they buy, why they return and which costs are necessary to serve them.",
    remember: "Before valuing a company, explain in plain English how it makes money.",
  },
  competition: {
    why: "Competitors influence prices, customer loyalty and future growth. A durable advantage matters only if it is difficult for rivals to copy or replace.",
    remember: "A moat is a durable advantage, not simply a famous brand.",
  },
  management: {
    why: "Leaders decide where company cash goes and how strategy is executed. Their incentives and track record can affect long-term shareholder outcomes.",
    remember: "Compare what management said with what the business later delivered.",
  },
  "risk-checklist": {
    why: "Research becomes dangerous when you only search for evidence that confirms what you already believe. A written risk checklist forces you to look for disconfirming evidence.",
    remember: "Ask what could make your thesis wrong before asking what could make the stock rise.",
  },
  thesis: {
    why: "A thesis turns scattered facts into a testable view. Writing the evidence, risks and conditions that would change your mind makes your reasoning auditable later.",
    remember: "A useful thesis can be tested, challenged and updated when facts change.",
  },
};

const researchMetricHelp: Record<string, { meaning: string; question: string }> = {
  revenue: { meaning: "Money from sales before expenses are subtracted.", question: "Is customer demand growing over time?" },
  "net-income": { meaning: "Profit remaining after the company's major expenses.", question: "Is profit keeping pace with revenue?" },
  assets: { meaning: "Resources the company reports owning or controlling.", question: "What resources support the business?" },
  liabilities: { meaning: "Obligations the company reports owing to others.", question: "How large are its obligations relative to its resources?" },
  cash: { meaning: "Cash and near-cash resources reported on the balance sheet.", question: "How much financial flexibility does the company have?" },
  "operating-cash-flow": { meaning: "Cash generated or used by the company's core operations.", question: "Does the core business turn activity into cash?" },
};

const EMPTY_PROFILE: LearnerProfile = { mastery: {}, attempts: {} };

const assistantReplies = [
  { test: /graph|chart|line/i, reply: "The chart shows how the stock price changed over the selected period. A rising line means the latest prices are generally higher—not that they will keep rising." },
  { test: /market cap|market capitalization/i, reply: "Market cap is the market value of all a company’s shares: current share price × total shares. It helps describe company size, not whether it is cheap or expensive." },
  { test: /price|value|worth/i, reply: "A stock’s displayed price is what one share last traded for. Price alone does not tell you whether the business is valuable—you also need earnings, growth, debt, cash flow and risk." },
  { test: /stock|share/i, reply: "A stock represents ownership in a company. One share is one small unit of that ownership. Its market price can rise or fall, so returns are never guaranteed." },
  { test: /buy|sell|invest/i, reply: "ATLAS won’t tell you what to buy or sell. I can help you understand the business, evidence, risks and valuation so you can form your own decision." },
];

function buildPath(points: Point[], width = 720, height = 250) {
  if (points.length < 2) return "";
  const values = points.map((point) => point.close);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;
  return points.map((point, index) => {
    const x = (index / (points.length - 1)) * width;
    const y = height - ((point.close - min) / range) * (height - 24) - 12;
    return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
}

export default function Home() {
  const [screen, setScreen] = useState<Screen>("home");
  const [symbol, setSymbol] = useState("AAPL");
  const [query, setQuery] = useState("");
  const [stock, setStock] = useState<StockData | null>(null);
  const [loading, setLoading] = useState(false);
  const [lessonStep, setLessonStep] = useState(0);
  const [quizAnswer, setQuizAnswer] = useState<number | null>(null);
  const [chatOpen, setChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [messages, setMessages] = useState<Message[]>(FRESH_CHAT);
  const [asking, setAsking] = useState(false);
  const [profile, setProfile] = useState<LearnerProfile>(EMPTY_PROFILE);
  const [recommendation, setRecommendation] = useState<LearningRecommendation | null>(null);
  const [profileReady, setProfileReady] = useState(false);
  const [research, setResearch] = useState<ResearchSnapshot | null>(null);
  const [researchIntelligence, setResearchIntelligence] = useState<ResearchIntelligence | null>(null);
  const [researchLoading, setResearchLoading] = useState(false);
  const chatSession = useRef(0);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      try {
        const saved = window.localStorage.getItem("atlas-learning-profile-v1");
        if (saved) setProfile(JSON.parse(saved));
      } catch {
        setProfile(EMPTY_PROFILE);
      } finally {
        setProfileReady(true);
      }
    }, 0);
    return () => window.clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (!profileReady) return;
    window.localStorage.setItem("atlas-learning-profile-v1", JSON.stringify(profile));
    fetch(`${ATLAS_API}/api/adaptive/recommend`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(profile),
    })
      .then((response) => response.ok ? response.json() : null)
      .then((data) => { if (data) setRecommendation(data); })
      .catch(() => setRecommendation(null));
  }, [profile, profileReady]);

  const closeChat = () => {
    chatSession.current += 1;
    setChatOpen(false);
    setMessages(FRESH_CHAT);
    setChatInput("");
    setAsking(false);
  };

  const openStock = (nextSymbol: string) => {
    setLoading(true);
    setStock(null);
    setSymbol(nextSymbol.toUpperCase());
    setScreen("stock");
  };

  useEffect(() => {
    if (screen !== "stock") return;
    let active = true;
    fetch(`/api/stock?symbol=${encodeURIComponent(symbol)}`)
      .then((response) => response.json())
      .then((data) => { if (active) setStock(data); })
      .catch(() => { if (active) setStock(null); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [screen, symbol]);

  const chartPath = useMemo(() => buildPath(stock?.points ?? []), [stock]);
  const positive = (stock?.change ?? 0) >= 0;
  const currentModuleId = learningCards[lessonStep].module;
  const currentModuleIndex = courseModules.findIndex((item) => item.id === currentModuleId);
  const currentModule = courseModules[currentModuleIndex];
  const moduleCards = learningCards.filter((item) => item.module === currentModuleId);
  const moduleStep = moduleCards.findIndex((item) => item.id === learningCards[lessonStep].id);
  const currentConceptContext = conceptContext[learningCards[lessonStep].id];
  const chatSuggestions = screen === "learn"
    ? [
        `Explain ${learningCards[lessonStep].title} even more simply`,
        `Why does ${learningCards[lessonStep].title} matter to an investor?`,
        `Give me another example of ${learningCards[lessonStep].title}`,
      ]
    : screen === "research"
      ? ["Explain revenue vs profit", "Why does cash flow matter?", `What should I verify about ${symbol}?`]
      : screen === "stock"
        ? ["What does this graph mean?", `How does ${symbol} make money?`, `What risks should I research for ${symbol}?`]
        : ["What is a stock?", "How do I start researching a company?", "What does risk mean in investing?"];

  const search = (event: FormEvent) => {
    event.preventDefault();
    if (query.trim()) openStock(query.trim());
  };

  const learnerLevel = useMemo(() => {
    const checked = learningCards.filter((item) => (profile.attempts[item.id] ?? 0) > 0).length;
    const strong = learningCards.filter((item) => (profile.mastery[item.id] ?? 0) >= 0.85).length;
    if (strong >= 4) return "Confident learner";
    if (checked >= 3) return "Building the foundation";
    if (checked > 0) return "Learning the basics";
    return "Learning the basics";
  }, [profile.attempts, profile.mastery]);

  const recordAnswer = async (choice: number) => {
    const lesson = learningCards[lessonStep];
    const correct = choice === lesson.answer;
    const attempts = (profile.attempts[lesson.id] ?? 0) + 1;
    setQuizAnswer(choice);
    try {
      const response = await fetch(`${ATLAS_API}/api/adaptive/update`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          concept_id: lesson.id,
          correct,
          confidence: correct ? 4 : 3,
          previous_mastery: profile.mastery[lesson.id] ?? 0.2,
          attempts,
        }),
      });
      if (!response.ok) throw new Error("Adaptive API unavailable");
      const data: { mastery_probability: number } = await response.json();
      setProfile((current) => ({
        mastery: { ...current.mastery, [lesson.id]: data.mastery_probability },
        attempts: { ...current.attempts, [lesson.id]: attempts },
      }));
    } catch {
      const fallbackMastery = correct ? Math.min(0.95, (profile.mastery[lesson.id] ?? 0.2) + 0.3) : Math.max(0.1, (profile.mastery[lesson.id] ?? 0.2) - 0.05);
      setProfile((current) => ({
        mastery: { ...current.mastery, [lesson.id]: fallbackMastery },
        attempts: { ...current.attempts, [lesson.id]: attempts },
      }));
    }
  };

  const openRecommendedLesson = () => {
    const nextId = recommendation?.next_concept_id;
    const index = learningCards.findIndex((item) => item.id === nextId);
    if (index >= 0) {
      setLessonStep(index);
      setQuizAnswer(null);
      setScreen("learn");
    } else {
      setScreen("learn");
    }
  };

  const openResearch = async () => {
    setScreen("research");
    setResearch(null);
    setResearchIntelligence(null);
    setResearchLoading(true);
    try {
      const [snapshotResponse, intelligenceResponse] = await Promise.all([
        fetch(`${ATLAS_API}/api/research/${encodeURIComponent(symbol)}`),
        fetch(`${ATLAS_API}/api/research/${encodeURIComponent(symbol)}/intelligence`),
      ]);
      if (!snapshotResponse.ok) throw new Error("Research API unavailable");
      setResearch(await snapshotResponse.json());
      if (intelligenceResponse.ok) setResearchIntelligence(await intelligenceResponse.json());
    } catch {
      setResearch(null);
    } finally {
      setResearchLoading(false);
    }
  };

  const askAtlas = async (event: FormEvent) => {
    event.preventDefault();
    const question = chatInput.trim();
    if (!question) return;
    setMessages((current) => [...current, { from: "user", text: question }]);
    setChatInput("");
    setAsking(true);
    const session = chatSession.current;
    try {
      const response = await fetch(`${ATLAS_API}/api/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          symbol: screen === "stock" ? symbol : null,
          learner_level: learnerLevel,
          current_concept: screen === "learn" ? learningCards[lessonStep].title : null,
          history: messages.slice(1).slice(-6).map((message) => ({
            role: message.from,
            text: message.text,
          })),
        }),
      });
      if (!response.ok) throw new Error("ATLAS API unavailable");
      const data: {
        answer: string;
        citations: Citation[];
        grounded: boolean;
        response_mode: "gemini" | "retrieval" | "safety";
        service_notice?: string | null;
      } = await response.json();
      if (session === chatSession.current) setMessages((current) => [...current, {
        from: "atlas",
        text: data.answer,
        citations: data.citations,
        grounded: data.grounded,
        responseMode: data.response_mode,
        serviceNotice: data.service_notice,
      }]);
    } catch {
      const matched = assistantReplies.find((item) => item.test.test(question));
      const reply = matched?.reply ?? "I can help you separate what a company does, how it earns money, what could go wrong, and which primary evidence to check. Start the ATLAS backend to enable cited answers.";
      if (session === chatSession.current) setMessages((current) => [...current, { from: "atlas", text: reply, grounded: false }]);
    } finally {
      if (session === chatSession.current) setAsking(false);
    }
  };

  return (
    <main className="app-shell">
      <header className="app-header">
        <button className="brand" onClick={() => setScreen("home")} aria-label="ATLAS home">
          <span className="brand-mark">A</span><span><strong>ATLAS</strong><small>Your Adaptive Stock Handbook</small></span>
        </button>
        <button className="ask-top" onClick={() => setChatOpen(true)}><span>?</span> Ask ATLAS</button>
      </header>

      <section className="screen-stage" aria-live="polite">
        {screen === "home" && <div className="screen home-screen">
          <div className="welcome-copy">
            <span className="eyebrow">YOUR ADAPTIVE STOCK HANDBOOK</span>
            <h1>Understand the market.<br /><em>One real stock at a time.</em></h1>
            <p>Learn the idea, see it in today’s market, and ask questions whenever something feels confusing.</p>
            <div className="home-actions">
              <button className="primary" onClick={openRecommendedLesson}>{Object.keys(profile.attempts).length ? "Continue learning" : "Start learning"} <b>→</b></button>
              <button className="secondary" onClick={() => setScreen("market")}>Explore today’s market</button>
              <button className="secondary path-action" onClick={() => setScreen("path")}>My learning path</button>
            </div>
            <div className="home-highlight"><span>NEW</span><div><b>Learn → explore → verify</b><small>Move from a simple idea to a real company and its official financial evidence.</small></div></div>
            <div className="trust-row"><span>✓ Beginner friendly</span><span>✓ Real market context</span><span>✓ Evidence you can verify</span></div>
          </div>
          <aside className="atlas-journey" aria-label="What you can do in ATLAS">
            <div className="journey-heading"><span className="eyebrow">YOUR ATLAS JOURNEY</span><h2>Learn it. See it.<br />Research it.</h2><p>Everything starts with plain English and moves toward real company evidence.</p></div>
            <div className="journey-grid">
              <button onClick={() => setScreen("learn")}><span>01</span><div><b>Learn the foundations</b><small>Start simple · build confidence</small></div><strong>→</strong></button>
              <button onClick={() => setScreen("market")}><span>02</span><div><b>Explore real stocks</b><small>Prices · charts · companies</small></div><strong>→</strong></button>
              <button onClick={() => { setSymbol("AAPL"); setScreen("stock"); setLoading(true); }}><span>03</span><div><b>Follow the evidence</b><small>Official filings · company financials</small></div><strong>→</strong></button>
            </div>
            <div className="journey-footer"><span>?</span><div><b>Questions are part of learning.</b><small>Ask ATLAS from any screen whenever something is unclear.</small></div></div>
          </aside>
        </div>}

        {screen === "learn" && <div className="screen learning-screen">
          <div className="screen-toolbar"><button onClick={() => setScreen("home")}>← Home</button><span>LEARNING PATH</span><small>{currentModule.title} · {learningCards[lessonStep].title}</small></div>
          <nav className="course-module-tabs" aria-label="ATLAS learning modules">
            {courseModules.map((module, index) => {
              const firstConcept = learningCards.findIndex((item) => item.module === module.id);
              return <button key={module.id} className={module.id === currentModuleId ? "active" : ""} onClick={() => { setLessonStep(firstConcept); setQuizAnswer(null); }}><span>0{index + 1}</span><b>{module.title}</b></button>;
            })}
          </nav>
          <div className="learn-layout">
            <aside className="step-rail" aria-label={`${currentModule.title} topics`}>{moduleCards.map((card) => { const index = learningCards.findIndex((item) => item.id === card.id); const score = profile.mastery[card.id] ?? 0; return <button key={card.id} onClick={() => { setLessonStep(index); setQuizAnswer(null); }} className={lessonStep === index ? "active" : score >= .65 ? "done" : ""}><b>{card.icon}</b><span>{card.title}</span></button>; })}</aside>
            <article className="learn-card"><span className="eyebrow">LET’S UNDERSTAND THIS</span><h2>{learningCards[lessonStep].title}</h2><p>{learningCards[lessonStep].body}</p><div className="lesson-context"><section><span>WHY THIS MATTERS</span><p>{currentConceptContext.why}</p></section><section><span>REMEMBER THIS</span><p>{currentConceptContext.remember}</p></section></div><div className="plain-example"><b>Real-world example:</b> {learningCards[lessonStep].example}</div></article>
            <aside className="quiz-card"><span className="eyebrow">CHECK YOUR UNDERSTANDING</span><h3>{learningCards[lessonStep].question}</h3>{learningCards[lessonStep].options.map((option, index) => <button key={option} onClick={() => recordAnswer(index)} className={quizAnswer === index ? index === learningCards[lessonStep].answer ? "correct" : "wrong" : ""}>{option}</button>)}{quizAnswer !== null && <p className={quizAnswer === learningCards[lessonStep].answer ? "success" : "retry"}>{quizAnswer === learningCards[lessonStep].answer ? "Exactly. That is one good check of your understanding." : "Not quite — try another answer. You can keep trying without leaving this part."}</p>}</aside>
          </div>
          <div className="bottom-nav learning-bottom"><button onClick={() => setScreen("path")}>View learning path</button><div><i style={{ width: `${((lessonStep + 1) / learningCards.length) * 100}%` }} /></div><button className="next" disabled={quizAnswer !== learningCards[lessonStep].answer} onClick={() => { setQuizAnswer(null); lessonStep < learningCards.length - 1 ? setLessonStep(lessonStep + 1) : setScreen("market"); }}>{quizAnswer !== learningCards[lessonStep].answer ? "Answer to continue" : lessonStep < learningCards.length - 1 ? moduleStep === moduleCards.length - 1 ? "Next section" : "Next topic" : "See it in the market"} →</button></div>
        </div>}

        {screen === "path" && <div className="screen path-screen">
          <div className="screen-toolbar"><button onClick={() => setScreen("home")}>← Home</button><span>YOUR ADAPTIVE PATH</span><small>Built around your progress</small></div>
          <div className="path-hero">
            <div><span className="eyebrow">ATLAS LEARNS HOW YOU LEARN</span><h2>Your path changes with every answer.</h2><p>There are no locked chapters. ATLAS watches what feels easy, what needs another explanation, and what you are ready to learn next.</p></div>
          </div>
          <div className="path-grid">
            <section className="next-card"><span className="eyebrow">RECOMMENDED NEXT</span><h3>{recommendation?.next_concept_title ?? "Start with what a company is"}</h3><p>{recommendation?.reason ?? "Begin with the simplest idea and ATLAS will adapt from there."}</p><button onClick={openRecommendedLesson}>Learn this now →</button></section>
            <section className="concept-map"><div className="map-title"><b>Your learning map</b><small>Choose where you want to continue</small></div><div className="module-switcher">{courseModules.map((module) => { const first = learningCards.findIndex((item) => item.module === module.id); return <button key={module.id} onClick={() => { setLessonStep(first); setQuizAnswer(null); setScreen("learn"); }}><b>{module.title}</b><small>{module.short}</small><span>Open →</span></button>; })}</div></section>
            <section className="coach-card"><span className="eyebrow">ATLAS COACH</span><h3>{recommendation?.weak_topics.length ? "Let's strengthen one part." : "Your foundation is taking shape."}</h3><p>{recommendation?.weak_topics.length ? `ATLAS noticed ${recommendation.weak_topics[0]} needs another pass. That is normal—your path will slow down there instead of pushing ahead.` : "Each check is only evidence, not a final grade. ATLAS becomes more confident only as you practice and revisit concepts."}</p><small className="coach-hint">Need an explanation? Use the single Ask ATLAS button at the top.</small></section>
          </div>
          <div className="bottom-nav"><button onClick={() => setScreen("home")}>Home</button><span className="market-note">Your learning profile stays on this device.</span><button className="next" onClick={() => setScreen("market")}>Explore a real stock →</button></div>
        </div>}

        {screen === "market" && <div className="screen market-screen">
          <div className="screen-toolbar"><button onClick={() => setScreen("home")}>← Home</button><span>EXPLORE THE MARKET</span><small>Choose a company</small></div>
          <div className="market-title"><div><span className="eyebrow">REAL COMPANIES, SIMPLE EXPLANATIONS</span><h2>Which company are you curious about?</h2></div><form onSubmit={search}><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search ticker, e.g. AAPL" aria-label="Search stock ticker" /><button>Search →</button></form></div>
          <div className="stock-grid">{stocks.map((item) => <button key={item.symbol} onClick={() => openStock(item.symbol)} style={{ "--accent": item.accent } as React.CSSProperties}><span className="stock-logo">{item.symbol[0]}</span><div><b>{item.symbol}</b><small>{item.name}</small></div><p>{item.idea}</p><i>View live chart →</i></button>)}</div>
          <div className="bottom-nav"><button onClick={() => setScreen("learn")}>← Learn first</button><span className="market-note">Market data can be delayed. Prices are educational context—not recommendations.</span><button className="next" onClick={() => openStock("AAPL")}>Open Apple →</button></div>
        </div>}

        {screen === "stock" && <div className="screen stock-screen">
          <div className="screen-toolbar"><button onClick={() => setScreen("market")}>← All stocks</button><span>STOCK EXPLORER</span><small>{stock?.source ?? "Loading market data"}</small></div>
          {loading && <div className="loading-card"><span /><h2>Loading {symbol}</h2><p>Bringing the market into focus…</p></div>}
          {!loading && stock && <div className="stock-layout">
            <section className="chart-card">
              <div className="quote-head"><div className="company-name"><span>{symbol[0]}</span><div><h2>{stock.name}</h2><small>{stock.symbol} · {stock.currency}</small></div></div><div className="quote"><strong>${stock.price.toFixed(2)}</strong><span className={positive ? "up" : "down"}>{positive ? "+" : ""}{stock.change.toFixed(2)} ({positive ? "+" : ""}{stock.changePercent.toFixed(2)}%)</span></div></div>
              <div className="chart-area"><div className="chart-labels"><span>1 month view</span><small>{stock.isDemo ? "Demo fallback" : "Live / delayed"} · Updated {new Date(stock.updatedAt).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}</small></div><svg viewBox="0 0 720 250" preserveAspectRatio="none" role="img" aria-label={`${stock.symbol} one month price chart`}><defs><linearGradient id="area" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor={positive ? "#2fc98f" : "#ef7c72"} stopOpacity=".30"/><stop offset="1" stopColor={positive ? "#2fc98f" : "#ef7c72"} stopOpacity="0"/></linearGradient></defs><path className="area" d={`${chartPath} L720,250 L0,250 Z`} fill="url(#area)"/><path className={positive ? "line positive" : "line negative"} d={chartPath}/></svg></div>
              <div className="chart-help"><strong>How to read this graph</strong><span>This line shows how the stock price moved during the period. Prices can rise or fall, and a past pattern does not predict a future return. Ask ATLAS whenever a part feels unclear.</span></div>
            </section>
            <aside className="company-guide"><span className="eyebrow">KNOW THE BUSINESS</span><h3>{companyFacts[symbol]?.description ?? `${stock.name} is a publicly traded company. Start by learning what it sells and how it earns money.`}</h3><div><span>HOW IT EARNS</span><p>{companyFacts[symbol]?.earns ?? "Review the company’s products, customers, revenue and recurring business lines."}</p></div><div><span>WHAT TO WATCH</span><p>{companyFacts[symbol]?.watch ?? "Revenue, profit, cash flow, debt, competition and company-specific risks."}</p></div><button onClick={openResearch}>Research official company facts <b>→</b></button></aside>
          </div>}
          {!loading && !stock && <div className="loading-card"><h2>We couldn’t load {symbol}.</h2><p>Check the ticker or try one of the companies from Market Explorer.</p><button onClick={() => setScreen("market")}>Return to market</button></div>}
          <div className="bottom-nav"><button onClick={() => setScreen("market")}>← Choose another stock</button><span className="market-note">Educational use only · Not investment advice</span><button className="next" onClick={() => setScreen("path")}>My learning path →</button></div>
        </div>}

        {screen === "research" && <div className="screen research-screen">
          <div className="screen-toolbar"><button onClick={() => setScreen("stock")}>← {symbol} chart</button><span>OFFICIAL COMPANY RESEARCH</span><small>Evidence from SEC filings</small></div>
          <div className="research-title"><div><span className="eyebrow">WHAT IS THIS PAGE?</span><h2>Research {research?.company_name ?? stock?.name ?? symbol}</h2><p><b>SEC</b> means the U.S. Securities and Exchange Commission. Public U.S. companies file official financial reports with it. ATLAS turns selected facts from those filings into plain-English cards below, while keeping the original source one click away.</p></div><a href={research?.source_url ?? "https://www.sec.gov/edgar/search/"} target="_blank" rel="noreferrer">View original SEC source ↗</a></div>
          {researchLoading && <div className="research-status">Loading primary-source financial facts…</div>}
          {!researchLoading && research && <div className="research-grid">{research.metrics.map((metric) => { const help = researchMetricHelp[metric.key]; return <article key={metric.key}><span>{metric.label}</span><strong>{metric.value === null ? "Not reported" : metric.unit === "USD" ? new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", notation: "compact", maximumFractionDigits: 1 }).format(metric.value) : metric.value.toLocaleString()}</strong><p>{help?.meaning}</p><em>{help?.question}</em><small>{metric.period ? `Period ending ${metric.period}` : "Latest available fact"}{metric.filed ? ` · filed ${metric.filed}` : ""}</small></article>; })}</div>}
          {!researchLoading && researchIntelligence && <section className="research-insight"><div className="insight-head"><div><span className="eyebrow">CONNECT THE NUMBERS</span><b>What these facts say together</b></div><span className={researchIntelligence.quality.status === "ready" ? "quality-ready" : "quality-partial"}>Evidence check · {researchIntelligence.quality.completeness_percent}% complete</span></div><div className="ratio-grid">{researchIntelligence.derived_metrics.map((metric) => <article key={metric.key}><strong>{metric.value === null ? "—" : `${metric.value.toFixed(1)}%`}</strong><b>{metric.label}</b><p>{metric.explanation}</p></article>)}</div>{researchIntelligence.quality.warnings.length > 0 && <p className="quality-note">{researchIntelligence.quality.warnings.join(" ")}</p>}</section>}
          {!researchLoading && research && !research.available && <div className="research-status">{research.notice ?? "No structured SEC facts were available for this ticker. Use the SEC link above to continue your research."}</div>}
          {!researchLoading && !research && <div className="research-status">The research service could not be reached. Your live price page still works; restart the ATLAS backend and try again.</div>}
          <div className="research-checklist"><b>A simple way to read these numbers</b><span>1. Sales — is revenue growing?</span><span>2. Profit — is income keeping up?</span><span>3. Cash — is the core business generating cash?</span><span>4. Position — compare assets and liabilities</span><span>5. Verify — check the original filing before drawing conclusions</span></div>
          <div className="bottom-nav"><button onClick={() => setScreen("stock")}>← Back to chart</button><span className="market-note">Primary-source facts can use different reporting periods. Always inspect the filing context.</span><button className="next" onClick={() => { const idx = learningCards.findIndex((item) => item.id === "filings"); setLessonStep(idx); setQuizAnswer(null); setScreen("learn"); }}>Learn how to read filings →</button></div>
        </div>}
      </section>

      {chatOpen && <div className="chat-backdrop" onClick={closeChat}><aside className="chat-panel" onClick={(event) => event.stopPropagation()}><header><div><span className="brand-mark">A</span><div><b>Ask ATLAS</b><small>Evidence-first beginner guide</small></div></div><button onClick={closeChat} aria-label="Close assistant">×</button></header><div className="messages">{messages.map((message, index) => <div key={index} className={message.from}><span>{message.text}</span>{message.citations && message.citations.length > 0 && <div className="message-sources"><small>Grounded in {message.citations.length} sources</small>{message.citations.map((citation) => <a key={citation.url} href={citation.url} target="_blank" rel="noreferrer">{citation.title} · {citation.source} ↗</a>)}</div>}{message.from === "atlas" && message.grounded === false && <small className="fallback-note">Safety guidance · ATLAS does not provide buy/sell recommendations</small>}</div>)}{asking && <div className="atlas typing">Checking trusted sources…</div>}</div><div className="suggestions">{chatSuggestions.map((suggestion) => <button key={suggestion} onClick={() => setChatInput(suggestion)}>{suggestion}</button>)}</div><form onSubmit={askAtlas}><input value={chatInput} onChange={(event) => setChatInput(event.target.value)} placeholder="Ask anything about this screen…" autoFocus/><button aria-label="Send question" disabled={asking}>↑</button></form><p>Educational only · Sources are linked so you can verify every answer.</p></aside></div>}
    </main>
  );
}
