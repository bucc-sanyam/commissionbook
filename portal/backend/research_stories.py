"""Editorial research stories. Facts come from RESEARCH_PROFILES (reviewed 8 Dec 2026).

Numbers in sentences are either quoted from the cited sources or computed from the
`fundamentals.rows` below by stock_analysis.calculations.fundamentals. Sentences about
prices are generated at runtime from the stored market snapshot, never written here.
"""

ACTS = {1: "The business", 2: "The numbers", 3: "The market", 4: "The verdict"}

STORIES = {
    "eq_bls_polymers": {
        "news_keywords": ["BLS Polymers", "BLSPOLY"],
        "kicker": "Equity story · NSE: BLSPOLY · Polymer compounds",
        "hook": "A maker of cable and pipeline materials whose profit grew almost seven-fold in four years. "
                "The question now is whether cash keeps pace with profit.",
        "market": {"symbol": "BLSPOLY.NS", "label": "NSE: BLSPOLY", "unit": "₹ / share", "is_proxy": False,
                   "subject": "BLS Polymers"},
        "fundamentals": {
            "basis": "Standalone, year ended March, rounded to the nearest ₹ crore",
            "source": 2,
            "rows": [
                {"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4, "operating_cash_flow": -13},
                {"year": "FY2023", "sales": 315, "operating_profit": 16, "net_profit": 6, "operating_cash_flow": -9},
                {"year": "FY2024", "sales": 296, "operating_profit": 16, "net_profit": 8, "operating_cash_flow": 3},
                {"year": "FY2025", "sales": 328, "operating_profit": 32, "net_profit": 21, "operating_cash_flow": 25},
                {"year": "FY2026", "sales": 349, "operating_profit": 42, "net_profit": 27, "operating_cash_flow": 35},
            ],
        },
        "chapters": [
            {"id": "business", "act": 1, "kind": "flow", "short": "What it does",
             "question": "What does BLS Polymers actually do?",
             "answer": "It turns plastic resins into specialised compounds that insulate and protect power and "
                       "telecom cables and coat pipelines. It also trades polymers made by others.",
             "flow": [
                 ["Buys resins and additives", "Prices move with petrochemical markets."],
                 ["Mixes specialised compounds", "Higher-specification grades can earn better prices."],
                 ["Sells to cable and pipe makers", "Customers qualify a supplier before they buy."],
                 ["Feeds power and telecom projects", "More projects do not automatically mean more orders for BLS."],
             ],
             "terms": []},
            {"id": "growth", "act": 2, "kind": "sales_bars", "short": "Growth",
             "question": "Is the business growing?",
             "answer": "Yes. Sales grew about 11% a year from FY2022 to FY2026, with one dip in FY2024.",
             "key_number": {"value": "11% a year", "label": "Average sales growth, FY2022–FY2026"},
             "lesson": "Sales (revenue) is the money a company receives for what it sells, before any costs. "
                       "Growth matters, but only if it is profitable and turns into cash. The next two chapters check both.",
             "terms": ["cagr"]},
            {"id": "profit", "act": 2, "kind": "profit_margin", "short": "Profitability",
             "question": "Is it becoming more profitable?",
             "answer": "Yes, markedly. Out of every ₹100 of sales, BLS kept about ₹4 as operating profit in FY2022 "
                       "and about ₹12 in FY2026.",
             "key_number": {"value": "12.0%", "label": "Operating margin in FY2026, up from 4.3% in FY2022"},
             "lesson": "Operating margin is operating profit divided by sales. A rising margin means each rupee of "
                       "sales leaves more profit, often because of better prices, a richer product mix or lower costs.",
             "terms": ["operating_margin", "eps"]},
            {"id": "cash", "act": 2, "kind": "cash_vs_profit", "short": "Cash",
             "question": "Does that profit turn into cash?",
             "answer": "Only recently. Cash flowed out in FY2022 and FY2023 despite reported profits; since FY2024 "
                       "it has been positive, and in FY2026 it was larger than profit.",
             "key_number": {"value": "1.30×", "label": "FY2026 operating cash flow ÷ net profit"},
             "extra": "Screener reports borrowings of ₹53 cr at March 2026, rising to ₹83 cr at September 2026. "
                      "These are different dates, so they should not be netted against the annual cash flow. [2]",
             "lesson": "Profit is an accounting measure; operating cash flow is the money that actually came in from "
                       "running the business. Money tied up in stock and unpaid customer bills can keep cash below profit.",
             "terms": ["cash_flow"]},
            {"id": "valuation", "act": 2, "kind": "valuation_lesson", "short": "Valuation",
             "question": "What is the market paying for it?",
             "answer": "Valuation links the price to the business. Read P/E alongside earnings quality, "
                       "cash flow and debt to judge what investors are paying for.",
             "lesson": "P/E tells you how many rupees buyers pay for ₹1 of yearly earnings per share. Compare it only "
                       "with similar companies and periods, and remember that very young listings can be volatile.",
             "terms": ["pe", "pb", "face_value"]},
            {"id": "shareholding", "act": 2, "kind": "shareholding", "short": "Ownership",
             "question": "Who owns the company, and how is it shifting?",
             "answer": "Tracking promoter, institutional, and retail stakes shows whether insiders are holding steady.",
             "terms": ["promoter_holding"]},
            {"id": "divergence", "act": 2, "kind": "growth_vs_price", "short": "Business vs price",
             "question": "Has the share price kept up with sales and profits?",
             "answer": "Comparing operating growth against stock price change highlights where expectations and fundamentals diverge.",
             "terms": ["cagr", "price_divergence"]},
            {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
             "question": "What does the price chart say?",
             "answer": "The chart shows how buyers and sellers have priced the story so far. It describes the past, "
                       "and BLS has only a short trading history.",
             "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
            {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
             "question": "What has happened recently?",
             "answer": "Two company updates in November explain much of the recent attention.",
             "terms": []},
            {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
             "question": "What could go right, and what could go wrong?",
             "answer": "The improvement in margins and cash is real but recent. Feedstock costs, borrowing and a short "
                       "price history are the main reasons for caution.",
             "terms": []},
            {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
             "question": "What should you remember?",
             "answer": "Three ideas carry the whole story.",
             "terms": []},
        ],
        "events": [
            {"date": "2026-11-18", "label": "Results", "title": "Results and investor presentation",
             "text": "The company filed a results release and an investor presentation. The indexed release reports "
                     "Q2 profit after tax of ₹10.54 cr. [4]", "affects": ["growth", "profit", "cash"]},
            {"date": "2026-11-23", "label": "Call", "title": "Q2 earnings call",
             "text": "Screener's summary of the BSE filing reports revenue of ₹125.56 cr, up 28.92% year on year, and "
                     "H1 profit after tax of ₹20.77 cr. Check the original transcript before relying on these figures. [3]",
             "affects": ["growth", "profit"]},
        ],
        "optimism": [
            "Operating margin widened from 4.3% in FY2022 to 12.0% in FY2026. [2]",
            "Operating cash flow turned positive in FY2024 and reached 1.30× net profit in FY2026. [2]",
            "September-quarter revenue rose 28.92% year on year, according to Screener's summary of the BSE filing. [3]",
        ],
        "caution": [
            "Resin and additive prices can squeeze margins when they rise faster than customer prices.",
            "Borrowings rose from ₹53 cr (March 2026) to ₹83 cr (September 2026). [2]",
            "Cash flow was negative in FY2022 and FY2023, so one strong year should not be extrapolated.",
            "The share has only a few weeks of trading history, and early prices can swing widely.",
        ],
        "scenarios": [
            {"case": "base", "name": "Steady", "text": "Margins hold near FY2026 levels and cash keeps pace with profit."},
            {"case": "bull", "name": "Stretch", "text": "Higher-specification compounds grow faster, lifting both sales and margins."},
            {"case": "bear", "name": "Squeeze", "text": "Feedstock costs outrun customer prices, margins slip back and borrowing rises."},
        ],
        "takeaways": [
            "Better profitability, more than faster sales, drove the recent improvement.",
            "Cash lagged profit for years before catching up. Watch whether that continues.",
            "With so little trading history, chart signals deserve less weight than the business numbers.",
        ],
        "lesson_term": "operating_margin",
        "valuation_peers": {
        "sector": "Specialty Polymer Compounds",
        "source": "Screener / NSE filings (fixture)",
        "company": {"name": "BLS Polymers", "symbol": "BLSPOLY", "pe": 24.2, "pb": 3.8},
        "peers": [
            {"name": "Ddev Plastiks", "symbol": "DDEVPLAST", "pe": 18.5, "pb": 3.1, "sales_growth_pct": 12.0, "op_margin_pct": 11.4},
            {"name": "Supreme Petrochem", "symbol": "SPLPETRO", "pe": 28.4, "pb": 4.9, "sales_growth_pct": 9.5, "op_margin_pct": 10.2},
            {"name": "Kkalpana Industries", "symbol": "KKALPANA", "pe": 16.2, "pb": 1.9, "sales_growth_pct": 6.8, "op_margin_pct": 7.5},
        ],
    },
    "shareholding": {
        "source": "BSE / NSE shareholding pattern (fixture)",
        "quarters": [
            {"quarter": "Mar 2026", "promoters_pct": 71.2, "fii_pct": 2.4, "dii_pct": 5.1, "retail_pct": 21.3, "shareholders": 18400, "pledged_pct": 0.0},
            {"quarter": "Jun 2026", "promoters_pct": 71.2, "fii_pct": 2.7, "dii_pct": 5.6, "retail_pct": 20.5, "shareholders": 17900, "pledged_pct": 0.0},
            {"quarter": "Sep 2026", "promoters_pct": 71.0, "fii_pct": 3.1, "dii_pct": 6.0, "retail_pct": 19.9, "shareholders": 17500, "pledged_pct": 0.0},
        ],
    },
    "growth_vs_price": {
        "basis": "cumulative",
        "source": "Company filings & exchange prices (fixture)",
        "rows": [
            {"horizon": "1Y", "basis": "cumulative", "sales_growth_pct": 14.0, "profit_growth_pct": 18.0, "price_change_pct": 12.0},
            {"horizon": "3Y", "basis": "cumulative", "sales_growth_pct": 42.0, "profit_growth_pct": 55.0, "price_change_pct": None},
            {"horizon": "5Y", "basis": "cumulative", "sales_growth_pct": None, "profit_growth_pct": None, "price_change_pct": None},
            {"horizon": "10Y", "basis": "cumulative", "sales_growth_pct": None, "profit_growth_pct": None, "price_change_pct": None},
        ],
    },
    },
}

STORIES["eq_technocraft_ventures"] = {
    "news_keywords": ["Technocraft Ventures", "TECHNOCRAF"],
    "kicker": "Equity story · NSE: TECHNOCRAF · Public infrastructure (EPC)",
    "hook": "A public-infrastructure contractor whose sales nearly tripled in four years. "
            "The catch: cash has lagged profit, and customers are taking longer to pay.",
    "market": {"symbol": "TECHNOCRAF.NS", "label": "NSE: TECHNOCRAF", "unit": "₹ / share", "is_proxy": False,
               "subject": "Technocraft Ventures"},
    "fundamentals": {
        "basis": "Standalone, year ended March, rounded to the nearest ₹ crore",
        "source": 1,
        "rows": [
            {"year": "FY2022", "sales": 121, "operating_profit": 14, "net_profit": 6, "operating_cash_flow": -8},
            {"year": "FY2023", "sales": 179, "operating_profit": 22, "net_profit": 11, "operating_cash_flow": 24},
            {"year": "FY2024", "sales": 226, "operating_profit": 34, "net_profit": 19, "operating_cash_flow": -3},
            {"year": "FY2025", "sales": 280, "operating_profit": 49, "net_profit": 28, "operating_cash_flow": 22},
            {"year": "FY2026", "sales": 345, "operating_profit": 71, "net_profit": 43, "operating_cash_flow": 29},
        ],
        "order_book": {"value": 1393, "label": "Order book reported on the Q2 FY2027 call", "source": 2},
    },
    "chapters": [
        {"id": "business", "act": 1, "kind": "flow", "short": "What it does",
         "question": "What does Technocraft Ventures actually do?",
         "answer": "It builds public infrastructure, mostly for government customers in northern India. It plans "
                   "projects, buys materials, carries out construction and is paid as work is certified.",
         "flow": [
             ["Bids for public projects", "Most customers are government bodies."],
             ["Wins contracts", "Each award adds to the order book: work still to be done."],
             ["Executes the work", "Materials, subcontractors and delays affect the margin."],
             ["Bills and collects", "Payment can arrive well after the work is done."],
         ],
         "terms": ["order_book"]},
        {"id": "growth", "act": 2, "kind": "sales_bars", "short": "Growth",
         "question": "Is the business growing?",
         "answer": "Fast. Sales grew about 30% a year from FY2022 to FY2026, and the reported order book is about "
                   "four times FY2026 sales.",
         "key_number": {"value": "30% a year", "label": "Average sales growth, FY2022–FY2026"},
         "lesson": "For a contractor, the order book shows work already won. It becomes sales only as projects are "
                   "executed, and cancellations or delays can shrink it.",
         "terms": ["cagr", "order_book"]},
        {"id": "profit", "act": 2, "kind": "profit_margin", "short": "Profitability",
         "question": "Is it becoming more profitable?",
         "answer": "Yes. Operating margin rose every year, from 11.6% in FY2022 to 20.6% in FY2026.",
         "key_number": {"value": "20.6%", "label": "Operating margin in FY2026, up from 11.6% in FY2022"},
         "lesson": "Contract margins depend on what was agreed at bidding time and on costs during execution. "
                   "Price-escalation clauses, penalties and delays can change the margin on work already won.",
         "terms": ["operating_margin", "eps"]},
        {"id": "cash", "act": 2, "kind": "cash_vs_profit", "short": "Cash",
         "question": "Does that profit turn into cash?",
         "answer": "Not fully. Over five years, operating cash flow was about 60% of net profit, and customers took "
                   "longer to pay in FY2026.",
         "key_number": {"value": "125 days", "label": "Debtor days in FY2026, up from 76 in FY2025 [1]"},
         "extra": "Screener reports debtor days of 125 in FY2026 against 76 in FY2025. The change deserves a closer "
                  "look rather than an assumption that it will persist. [1]",
         "lesson": "When government customers take longer to approve and pay bills, a contractor can report profit "
                   "while its cash is still tied up in receivables. That gap may have to be funded with borrowing.",
         "terms": ["cash_flow", "receivable_days"]},
        {"id": "valuation", "act": 2, "kind": "valuation_lesson", "short": "Valuation",
         "question": "What is the market paying for it?",
         "answer": "Valuation connects the share price to earnings. Consider whether growth, cash conversion "
                   "and debt justify what investors are paying.",
         "lesson": "Fast growth often comes with a higher P/E. Compare contractors only after checking cash "
                   "conversion, debt and how much of the order book is likely to be executed.",
         "terms": ["pe", "pb"]},
        {"id": "shareholding", "act": 2, "kind": "shareholding", "short": "Ownership",
         "question": "Who owns the company, and how is it shifting?",
         "answer": "Tracking promoter, institutional, and retail stakes shows whether insiders are holding steady.",
         "terms": ["promoter_holding"]},
        {"id": "divergence", "act": 2, "kind": "growth_vs_price", "short": "Business vs price",
         "question": "Has the share price kept up with sales and profits?",
         "answer": "Comparing operating growth against stock price change highlights where expectations and fundamentals diverge.",
         "terms": ["cagr", "price_divergence"]},
        {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
         "question": "What does the price chart say?",
         "answer": "The chart shows how the market has priced the growth story since trading began. It describes "
                   "the past only.",
         "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
        {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
         "question": "What has happened recently?",
         "answer": "Half-year results and an earnings call added detail on profit, new awards and the order book.",
         "terms": []},
        {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
         "question": "What could go right, and what could go wrong?",
         "answer": "Growth and margins are strong. Cash collection, customer concentration and execution are the "
                   "points to watch.",
         "terms": []},
        {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
         "question": "What should you remember?",
         "answer": "Three ideas carry the whole story.",
         "terms": []},
    ],
    "events": [
        {"date": "2026-11-14", "label": "H1", "title": "Half-year results",
         "text": "The indexed BSE release reports H1 FY2027 profit after tax of ₹21.70 cr and a sewer-line "
                 "contract. [3]", "affects": ["profit", "growth"]},
        {"date": "2026-11-23", "label": "Call", "title": "Q2 earnings call",
         "text": "Screener's index of the BSE transcript reports a ₹1,393 cr order book and a ₹196.47 cr Delhi Jal "
                 "Board award. Backlog and awarded value are not booked revenue. [2]", "affects": ["growth", "cash"]},
    ],
    "optimism": [
        "Sales grew about 30% a year from FY2022 to FY2026, and operating margin widened to 20.6%. [1]",
        "The reported order book of ₹1,393 cr is about four times FY2026 sales. [2]",
        "A ₹196.47 cr Delhi Jal Board award was reported on the Q2 call. [2]",
    ],
    "caution": [
        "Over five years, operating cash flow was about 60% of net profit, and it was negative in FY2022 and FY2024. [1]",
        "Debtor days rose from 76 in FY2025 to 125 in FY2026. [1]",
        "Most customers are government bodies in one region, so a single setback can matter more.",
        "Project delays, cost overruns or cancellations can reduce both the order book and margins.",
    ],
    "scenarios": [
        {"case": "base", "name": "Steady execution", "text": "Projects proceed on schedule, margins hold and collections improve."},
        {"case": "bull", "name": "Faster growth", "text": "New awards and quicker execution lift sales while cash keeps pace."},
        {"case": "bear", "name": "Cash squeeze", "text": "Payments slow further, borrowing rises and delays cut into margins."},
    ],
    "takeaways": [
        "Growth has been fast and margins have widened every year.",
        "Cash collection is the key question. Watch receivable days and operating cash flow.",
        "An order book is work to do, not money in the bank.",
    ],
    "lesson_term": "receivable_days",
    "valuation_peers": {
        "sector": "Engineering & EPC",
        "source": "Screener / NSE filings (fixture)",
        "company": {"name": "Technocraft Ventures", "symbol": "TECHNOCRAF", "pe": 19.5, "pb": 2.9},
        "peers": [
            {"name": "Techno Electric", "symbol": "TECHNOE", "pe": 32.0, "pb": 5.2, "sales_growth_pct": 21.0, "op_margin_pct": 14.5},
            {"name": "KEC International", "symbol": "KEC", "pe": 26.5, "pb": 4.1, "sales_growth_pct": 15.0, "op_margin_pct": 7.2},
            {"name": "Kalpataru Projects", "symbol": "KPIL", "pe": 22.8, "pb": 3.2, "sales_growth_pct": 17.5, "op_margin_pct": 8.4},
        ],
    },
    "shareholding": {
        "source": "BSE / NSE shareholding pattern (fixture)",
        "quarters": [
            {"quarter": "Mar 2026", "promoters_pct": 66.8, "fii_pct": 3.5, "dii_pct": 7.2, "retail_pct": 22.5, "shareholders": 22100, "pledged_pct": 0.0},
            {"quarter": "Jun 2026", "promoters_pct": 66.8, "fii_pct": 3.9, "dii_pct": 7.8, "retail_pct": 21.5, "shareholders": 21400, "pledged_pct": 0.0},
            {"quarter": "Sep 2026", "promoters_pct": 66.9, "fii_pct": 4.2, "dii_pct": 8.1, "retail_pct": 20.8, "shareholders": 20800, "pledged_pct": 0.0},
        ],
    },
    "growth_vs_price": {
        "basis": "cumulative",
        "source": "Company filings & exchange prices (fixture)",
        "rows": [
            {"horizon": "1Y", "basis": "cumulative", "sales_growth_pct": 16.0, "profit_growth_pct": 22.0, "price_change_pct": 8.0},
            {"horizon": "3Y", "basis": "cumulative", "sales_growth_pct": 48.0, "profit_growth_pct": 61.0, "price_change_pct": None},
            {"horizon": "5Y", "basis": "cumulative", "sales_growth_pct": None, "profit_growth_pct": None, "price_change_pct": None},
            {"horizon": "10Y", "basis": "cumulative", "sales_growth_pct": None, "profit_growth_pct": None, "price_change_pct": None},
        ],
    },
}

STORIES["cmd_mcx_gold"] = {
    "news_keywords": ["gold price", "MCX gold", "bullion", "gold ETF"],
    "kicker": "Commodity story · MCX GOLD · Precious metals",
    "hook": "Gold earns no profit and pays no interest, yet investors, jewellers and central banks keep buying it. "
            "Learn what moves its price in India, and why a futures contract is different from a gold coin.",
    "market": {"symbol": "GOLDBEES.NS", "label": "NSE: GOLDBEES (proxy)", "unit": "₹ / ETF unit", "is_proxy": True,
               "subject": "Gold ETF proxy (GOLDBEES)",
               "proxy_note": "Until licensed MCX data is connected, this chapter uses Nippon India ETF Gold BeES, an "
                             "exchange-traded fund that holds gold, as a stand-in for the Indian gold price. Its units, "
                             "costs and trading hours differ from MCX GOLD futures.",
                "proxy_outlook_title": "Gold proxy only.",
                "proxy_outlook_note": "These are GOLDBEES ETF prices per unit, not MCX GOLD prices per 10 g or futures targets. They cannot be applied to an MCX lot."},
    "lot": {"quote_quantity": 10, "lot_quantity": 1000, "physical_unit": "g", "currency": "INR", "ratio": 100,
            "quote_label": "per 10 g", "move_label": "Price move per 10 g",
            "formula": "Change in contract value = move per 10 g × 100 × lots", "move_max": 2000},
    "demand": {
        "title": "Global gold demand breakdown in Q3 2026, tonnes", "source": 1,
        "caption": "Mutually exclusive Q3 2026 global categories (excludes India subset to avoid double counting). [1]",
        "rows": [["Central banks (net)", 321], ["Jewellery consumption", 313],
                 ["Bar and coin", 268], ["ETF inflows", 211], ["Technology", 85]],
    },
    "chapters": [
        {"id": "business", "act": 1, "kind": "flow", "short": "What it is",
         "question": "What are you actually buying with MCX GOLD?",
         "answer": "A futures contract linked to the Indian gold price, not a gold bar you own. It is quoted in "
                   "rupees per 10 grams, traded in 1 kg lots and expires on a set date.",
         "flow": [
             ["Gold is mined and recycled", "Q3 2026 supply totalled 1,368.6 t (1,070.9 t mine + 314.5 t scrap, net of 16.8 t de-hedging). [1]"],
             ["Buyers compete for it", "Central banks, ETFs, bar/coin buyers, jewellers and technology firms. [1]"],
             ["The world prices it in dollars", "LBMA PM averaged ~US$4,262/oz in Q3 2026; real yields and USD move global parity."],
             ["India adds FX, duty & roll", "USD/INR, import duties, local premiums/discounts and MCX roll spreads shape local returns."],
         ],
         "terms": ["quote_unit_vs_lot_size", "expiry"]},
        {"id": "demand", "act": 2, "kind": "demand_bars", "short": "Who buys",
         "question": "Who is buying gold right now?",
         "answer": "Central banks (321 t, +42% YoY) and global ETFs (211 t) drove demand, while high prices discouraged jewellery and Indian retail buyers.",
         "key_number": {"value": "211 t", "label": "Global gold ETF inflows in Q3 2026 (plus 321 t central-bank buying) [1]"},
         "lesson": "Gold has no earnings, so its 'fundamentals' are demand, inelastic mine/scrap supply, and official-sector policy. Different buyers react to different forces: jewellery and India scrap to high rupee prices, ETFs to real yields, and central banks to reserves.",
         "terms": []},
        {"id": "drivers", "act": 2, "kind": "drivers", "short": "What moves it",
         "question": "What moves the price?",
         "answer": "US real yields, the US dollar, USD/INR, India import duties/basis and central-bank plus ETF flows. An MCX futures return combines USD gold, FX and calendar roll carry.",
         "drivers": [
             ["If US real yields rise", "Gold pays no interest, so holding it gives up more real yield.", "Often a headwind"],
             ["If the US dollar strengthens", "Dollar-priced bullion becomes costlier in foreign currencies.", "Often a headwind"],
             ["If the rupee weakens or duties shift", "USD/INR depreciation and customs duty changes lift domestic landed parity independently of spot.", "Raises the Indian price"],
             ["If central banks or ETFs keep buying", "Reserve diversification and ETF inflows tighten above-ground supply even when jewellery slumps.", "Often supportive"],
         ],
         "terms": ["real_yield"]},
        {"id": "contract", "act": 2, "kind": "lot_lesson", "short": "One lot",
         "question": "What does one MCX GOLD lot mean in rupees?",
         "answer": "The quote is per 10 grams, but one standard lot is 1 kilogram, which is 100 times larger — so small basis or USD/INR moves amplify margin swings.",
         "lesson": "Margin covers only a fraction of a 1 kg lot's notional value. Rolling expiring contracts adds calendar-spread drag or gain and variation-margin cash needs; an ETF or physical coin behaves differently.",
         "terms": ["quote_unit_vs_lot_size", "rollover"]},
        {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
         "question": "What does the price chart say?",
         "answer": "The chart shows how the Indian gold price has moved over the past year, using a listed gold fund "
                   "as a stand-in for MCX prices.",
         "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
        {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
         "question": "What has happened recently?",
         "answer": "Q3 2026 World Gold Council data showed global volume flat at 1,369 t despite +22% value surge, as official and ETF buying offset weak jewellery.",
         "terms": []},
        {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
         "question": "What could go right, and what could go wrong?",
         "answer": "Watchlist for a 3–6 month MCX GOLD futures exposure: central-bank and ETF inflows support prices, while stretched valuation relative to physical demand, real-yield rebounds, duty/rupee shifts and roll leverage create symmetric risk.",
         "terms": []},
        {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
         "question": "What should you remember?",
         "answer": "Three ideas carry the whole story.",
         "terms": []},
    ],
    "events": [
        {"when": "Q3 2026", "title": "Q3 2026 demand: central banks and ETFs lead",
         "text": "World Gold Council estimates total Q3 2026 supply at 1,368.6 t (1,070.9 t record Q3 mine output; 314.5 t recycling, -8% YoY) against 1,369 t demand, led by 321 t central-bank buying (+42% YoY) and 211 t ETF inflows alongside 268 t bar/coin demand. [1]",
         "affects": ["demand", "drivers"]},
        {"when": "Q3 2026", "title": "Q3 2026 India & jewellery: value vs volume divergence",
         "text": "Global jewellery consumption fell 17% YoY to 313 t, while India bar & coin demand dropped 40% YoY to 55 t (India total volume 162 t, -29% YoY, even as rupee value spent rose 3% YoY amid discounts vs parity). [1][3]",
         "affects": ["demand", "drivers"]},
    ],
    "optimism": [
        "Central banks bought 321 tonnes net (+42% YoY) and global gold ETFs added 211 tonnes in Q3 2026, keeping total demand at 1,369 tonnes even as jewellery slowed. [1]",
        "Recycled gold supply fell 8% YoY to a 3-year low (314.5 t) despite record prices, limiting scrap-driven supply expansion. [1]",
        "Rupee weakness or tighter domestic premiums can cushion or lift MCX INR prices even when dollar gold consolidates.",
    ],
    "caution": [
        "Jewellery fell 17% YoY globally (313 t) and Indian bar/coin fell 40% YoY (55 t), leaving price dependent on continued ETF and central-bank inflows. [1][3]",
        "Higher US real yields, a firmer US dollar or a stronger rupee directly compress INR bullion returns.",
        "Primary vehicle trap: MCX GOLD carries contract expiry, calendar roll/contango drag, variation-margin calls (100× lot multiplier per 10 g quote) and Indian customs-duty/parity risk — GOLDBEES ETF units cannot be scaled to futures lots.",
        "Mine output hit a Q3 record of 1,070.9 t (+3% YoY), and gold produces no cash flows, so drawdowns can persist if investment flows reverse.",
    ],
    "scenarios": [
        {"case": "base", "name": "Flows offset jewellery", "text": "Steady central-bank buying offsets softer physical jewellery and high-base Indian retail volumes; MCX GOLD consolidates near roll parity."},
        {"case": "bull", "name": "Real yields fall", "text": "US real yields drop or geopolitical/FX uncertainty rises alongside weaker USD/INR, accelerating ETF and sovereign inflows."},
        {"case": "bear", "name": "Yields & parity squeeze", "text": "Higher real yields halt ETF inflows while firmer USD/INR or steeper domestic parity discounts push MCX futures lower alongside roll drag."},
    ],
    "watch": [
        "Quarterly · WGC Gold Demand Trends: watch whether central-bank net buying stays above ~200–250 t/quarter and ETF flows remain positive.",
        "Weekly/Monthly · US 10-year TIPS real yield & DXY: sustained move higher tightens gold's opportunity cost.",
        "Ongoing · USD/INR, India bullion import parity/discounts and customs-duty announcements before rolling near-month MCX contracts.",
    ],
    "takeaways": [
        "Gold has no earnings. Demand, interest rates and currencies drive its price.",
        "In India, the rupee matters as much as the dollar price of gold.",
        "MCX GOLD is a leveraged futures contract with an expiry, not a gold bar you own.",
    ],
    "lesson_term": "quote_unit_vs_lot_size",
    "stats": [
        {"label": "MCX quote unit", "value": "₹ / 10 g", "note": "Standard GOLD contract"},
        {"label": "Lot size", "value": "1 kg", "note": "100 × the quoted 10 g"},
    ],
}

for story in STORIES.values():
    story["chapters"].append({
        "id": "outlook", "act": 4, "kind": "outlook", "short": "Our outlook",
        "question": "Where could the price go from here?",
        "answer": "Connect the business story to three possible paths. These automatically calculated ranges "
                  "are illustrative scenarios, not investment recommendations or validated predictions.",
        "terms": [],
    })
