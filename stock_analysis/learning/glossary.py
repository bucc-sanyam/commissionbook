"""Versioned glossary definitions, calculators, and concept checks."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from stock_analysis.config import DEFAULT_CONFIG
from stock_analysis.contracts import GlossaryEntry, LearningProgress


GLOSSARY_ENTRIES: dict[str, GlossaryEntry] = {
    "pe": GlossaryEntry(
        term_id="pe",
        version=1,
        term="P/E (Price-to-Earnings)",
        short_definition="The share price divided by annual earnings per share (EPS). It shows how many rupees investors pay for ₹1 of annual profit.",
        why_it_matters="Helps compare whether an equity like BLS Polymers or Technocraft Ventures is priced richly or modestly relative to its earnings.",
        formula="P/E = Share Price (₹) / Annual EPS (₹)",
        example_inputs={"price": 247.4, "eps": 10.22, "period": "TTM", "basis": "consolidated"},
        limitation="Not meaningful when earnings are negative or distorted by one-time exceptional gains or losses.",
        check_question="If a stock trades at ₹240 and its trailing 12-month EPS is ₹12, what is its P/E?",
        check_options=["10x", "20x", "28.8x"],
        check_answer_index=1,
        check_explanation="P/E = 240 / 12 = 20x. Always check whether EPS is trailing (TTM) or forward, and whether exceptional items are excluded.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratios-part-3/",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind="pe",
    ),
    "pb": GlossaryEntry(
        term_id="pb",
        version=1,
        term="P/B (Price-to-Book)",
        short_definition="The share price divided by recorded net assets (book value) per share.",
        why_it_matters="Useful for asset-heavy manufacturing and industrial businesses where plant and working capital matter.",
        formula="P/B = Share Price (₹) / Book Value per Share (₹)",
        example_inputs={"price": 247.4, "book_value_per_share": 65.1},
        limitation="Book value reflects historical accounting cost, not market replacement value, and is unhelpful if net worth is negative.",
        check_question="When is P/B most misleading?",
        check_options=[
            "When comparing two banks with similar accounting",
            "When a company has negative book value or mostly intangible brand value",
            "When the share price is above ₹100",
        ],
        check_answer_index=1,
        check_explanation="Negative or heavily intangible-driven book value distorts P/B.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratios-part-3/",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind="pb",
    ),
    "face_value": GlossaryEntry(
        term_id="face_value",
        version=1,
        term="Face Value",
        short_definition="The nominal value assigned to each share in the company's share-capital records (commonly ₹1, ₹2, ₹5, or ₹10 in India).",
        why_it_matters="Stock splits divide the face value, and Indian companies often announce dividends as a percentage of face value rather than market price.",
        formula="Dividend per Share (₹) = Face Value (₹) × Dividend %",
        example_inputs={"face_value": 10.0, "dividend_pct": 50.0},
        limitation="Face value does not measure a company's market worth; a ₹10 face-value stock is not inherently cheaper than a ₹2 face-value stock.",
        check_question="If face value is ₹10 and a company declares a 50% dividend, what is the dividend per share?",
        check_options=["₹5", "₹50", "₹0.50"],
        check_answer_index=0,
        check_explanation="50% of ₹10 face value equals ₹5 per share, regardless of the current market price.",
        source_url="https://zerodha.com/varsity/chapter/five-corporate-actions-and-its-impact-on-stock-prices/",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind="face_value_dividend",
    ),
    "eps": GlossaryEntry(
        term_id="eps",
        version=1,
        term="EPS (Earnings Per Share)",
        short_definition="Net profit attributed to each ordinary share over a reporting period.",
        why_it_matters="Shows per-share profitability and is the denominator for P/E. Diluted EPS accounts for potential new shares.",
        formula="EPS = Net Profit (₹) / Weighted Average Shares",
        example_inputs={"net_profit_cr": 102.2, "shares_cr": 10.0, "basis": "diluted"},
        limitation="Can be boosted by share buybacks or one-time gains without underlying operating growth.",
        check_question="Why do analysts prefer diluted EPS over basic EPS?",
        check_options=[
            "It includes potential shares from options or convertibles",
            "It ignores taxes",
            "It always produces a higher number",
        ],
        check_answer_index=0,
        check_explanation="Diluted EPS reflects the conservative per-share profit if convertible securities become shares.",
        source_url="https://zerodha.com/varsity/chapter/understanding-pl-statement-part2/",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind="eps",
    ),
    "cash_flow": GlossaryEntry(
        term_id="cash_flow",
        version=1,
        term="Operating Cash Flow",
        short_definition="Actual cash generated by core business operations after collecting from customers and paying suppliers.",
        why_it_matters="A company can report accounting profit while running low on cash if customer receivables pile up.",
        formula="Cash Flow Conversion = Operating Cash Flow / Net Profit",
        example_inputs={"operating_cash_flow": 95.0, "net_profit": 102.2},
        limitation="Single-quarter cash flow can be lumpy due to inventory or tax payment timing.",
        check_question="If net profit rises sharply but operating cash flow is negative, what should you check?",
        check_options=[
            "Whether customer receivables or inventory jumped",
            "Whether the face value changed",
            "Nothing, accounting profit is always cash",
        ],
        check_answer_index=0,
        check_explanation="Rising receivables or inventory tie up cash even when accounting revenue is booked.",
        source_url="https://zerodha.com/varsity/chapter/cash-flow-statement/",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind=None,
    ),
    "order_book": GlossaryEntry(
        term_id="order_book",
        version=1,
        term="Order Book",
        short_definition="The total value of contracted customer orders awaiting execution and delivery.",
        why_it_matters="For engineering and industrial firms like Technocraft Ventures, order-book size indicates future revenue visibility.",
        formula="Book-to-Bill = New Orders / Revenue in Period",
        example_inputs={"order_book_cr": 1450.0, "annual_revenue_cr": 980.0},
        limitation="Orders only become profit if executed on time, within cost budgets, and collected from customers.",
        check_question="Does a large order book guarantee higher profit?",
        check_options=[
            "Yes, orders always convert at fixed margins",
            "No, execution delays or cost inflation can squeeze margins",
        ],
        check_answer_index=1,
        check_explanation="Execution, input costs, and payment collection determine whether orders turn into cash profit.",
        source_url="https://en.wikipedia.org/wiki/Book-to-bill_ratio",
        reviewed_at="2026-12-08",
        applicability=["equity", "ipo"],
        calculator_kind=None,
    ),
    "rsi": GlossaryEntry(
        term_id="rsi",
        version=1,
        term="RSI (Relative Strength Index)",
        short_definition="A momentum indicator (0 to 100) comparing recent average price gains to recent average losses over a lookback period (typically 14 sessions).",
        why_it_matters="Helps gauge whether recent price movement has been unusually strong or stretched.",
        formula="RSI = 100 - (100 / (1 + Avg Gain / Avg Loss))",
        example_inputs={"lookback_days": 14, "current_rsi": 58.4},
        limitation="In a strong trend, RSI can stay above 70 or below 30 for weeks without an immediate reversal.",
        check_question="What does an RSI of 75 alone tell you?",
        check_options=[
            "Recent gains have been strong relative to losses, not a guaranteed reversal",
            "The company's earnings doubled",
        ],
        check_answer_index=0,
        check_explanation="RSI measures recent price momentum, not fundamental value or guaranteed turning points.",
        source_url="https://zerodha.com/varsity/chapter/indicators-part-1/",
        reviewed_at="2026-12-08",
        applicability=["equity", "commodity"],
        calculator_kind=None,
    ),
    "quote_unit_vs_lot_size": GlossaryEntry(
        term_id="quote_unit_vs_lot_size",
        version=1,
        term="Quote Unit vs Lot Size (Futures)",
        short_definition="Futures are often quoted per small unit (like ₹ / 10 g for MCX Gold or ₹ / 1 kg for MCX Silver), while one standard contract lot covers a much larger quantity (1 kg = 100 × 10 g, or 30 kg).",
        why_it_matters="For example, a ₹100 move in MCX Gold (quoted per 10 g) changes a 1 kg lot's value by ₹10,000 before costs, and a ₹100 move in MCX Silver (per 1 kg) changes a 30 kg lot by ₹3,000.",
        formula="Contract Exposure (₹) = Quoted Price × (Lot Quantity ÷ Quote Quantity)",
        example_inputs={"quote_per_10g": 77290.0, "move_per_10g": 100.0, "lot_multiplier": 100},
        limitation="Lot size, margin deposit, and total contract exposure are distinct quantities; margin is only a fraction of exposure.",
        check_question="If MCX GOLD rises by ₹100 per 10 g, what is the value change on one 1 kg lot?",
        check_options=["₹100", "₹1,000", "₹10,000"],
        check_answer_index=2,
        check_explanation="1 kg = 1,000 g = 100 units of 10 g. So ₹100 × 100 = ₹10,000.",
        source_url="https://www.mcxindia.com/en/products/bullion/gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind="mcx_gold_lot",
    ),
    "expiry": GlossaryEntry(
        term_id="expiry",
        version=1,
        term="Contract Expiry",
        short_definition="The final date on which a specific futures contract settles or expires.",
        why_it_matters="A single MCX GOLD contract cannot be used directly for horizons beyond its expiry date.",
        formula=None,
        example_inputs={"contract": "FUTCOM/GOLD/05FEB2027", "expiry": "2027-02-05"},
        limitation="Liquidity often shifts to the next contract several days before the formal expiry date.",
        check_question="Why does a 1-year forecast need a rolling MCX GOLD reference series?",
        check_options=[
            "Because a single near-month contract expires before 1 year",
            "Because gold has no expiry",
        ],
        check_answer_index=0,
        check_explanation="A single futures contract only exists until its expiry date.",
        source_url="https://www.mcxindia.com/en/products/bullion/gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind=None,
    ),
    "rollover": GlossaryEntry(
        term_id="rollover",
        version=1,
        term="Futures Rollover",
        short_definition="Shifting a reference series or position from an expiring near-month contract to the next active contract.",
        why_it_matters="Roll dates and price gaps between contracts must be documented so long-horizon evaluations stay accurate.",
        formula=None,
        example_inputs={"roll_rule": "5 trading days before expiry"},
        limitation="The next contract may trade at a different price (contango or backwardation) due to carry costs.",
        check_question="Why must roll dates be marked on a rolling reference chart?",
        check_options=[
            "So price steps between contracts are not mistaken for spot returns",
            "To hide missing data",
        ],
        check_answer_index=0,
        check_explanation="Marking roll dates separates contract-switch price differences from actual market moves.",
        source_url="https://www.cmegroup.com/education/lessons/product-gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind=None,
    ),
    "operating_margin": GlossaryEntry(
        term_id="operating_margin", version=1, term="Operating Margin",
        short_definition="Operating profit as a percentage of sales. It shows how many rupees of operating profit a company keeps from every ₹100 of sales.",
        why_it_matters="A rising margin means each rupee of sales leaves more profit, which can come from better prices, a richer product mix or lower costs.",
        formula="Operating Margin (%) = Operating Profit ÷ Sales × 100",
        example_inputs={"operating_profit": 42, "sales": 349, "unit": "₹ crore", "period": "FY2026"},
        limitation="Margins differ by industry, and one-off items or accounting changes can move them. Compare similar companies and periods.",
        check_question="A company has sales of ₹200 crore and operating profit of ₹30 crore. What is its operating margin?",
        check_options=["6.7%", "15%", "30%"], check_answer_index=1,
        check_explanation="₹30 crore ÷ ₹200 crore = 0.15, which is 15%.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratio-analysis/", reviewed_at="2026-12-08", applicability=["equity", "ipo"], calculator_kind="operating_margin",
    ),
    "cagr": GlossaryEntry(
        term_id="cagr", version=1, term="CAGR (Compound Annual Growth Rate)",
        short_definition="The steady yearly growth rate that would take a value from its starting level to its ending level over a period.",
        why_it_matters="It summarises several years of uneven growth in one number, so companies and periods are easier to compare.",
        formula="CAGR = (Ending value ÷ Starting value)^(1 ÷ years) − 1",
        example_inputs={"start": 230, "end": 349, "years": 4, "unit": "₹ crore"},
        limitation="CAGR hides the path. A dip in a middle year does not show up in the single number.",
        check_question="Sales grow from ₹100 crore to ₹121 crore over two years. What is the CAGR?",
        check_options=["10%", "10.5%", "21%"], check_answer_index=0,
        check_explanation="(121 ÷ 100)^(1/2) − 1 = 1.1 − 1 = 10% a year.",
        source_url="https://zerodha.com/varsity/chapter/measuring-mutual-fund-returns/", reviewed_at="2026-12-08", applicability=["equity", "commodity", "ipo"], calculator_kind="cagr",
    ),
    "moving_average": GlossaryEntry(
        term_id="moving_average", version=1, term="Moving Average",
        short_definition="The average closing price over a fixed number of recent sessions, recalculated every day.",
        why_it_matters="It smooths out daily noise so the direction of the trend is easier to see. Analysts often compare a short and a long average.",
        formula="20-day average = sum of the last 20 closes ÷ 20",
        example_inputs={"window": 20},
        limitation="It lags the price and needs enough history: a 200-day average needs at least 200 sessions.",
        check_question="Price is above its 20-day average, which is above its 50-day average. How is that usually described?",
        check_options=["An uptrend", "A downtrend", "A guaranteed rise tomorrow"], check_answer_index=0,
        check_explanation="That arrangement is the usual description of an uptrend. It describes the past, not what happens next.",
        source_url="https://zerodha.com/varsity/chapter/moving-averages/", reviewed_at="2026-12-08", applicability=["equity", "commodity"],
    ),
    "volatility": GlossaryEntry(
        term_id="volatility", version=1, term="Volatility",
        short_definition="How much a price typically moves up or down over a period.",
        why_it_matters="Higher volatility means wider swings in both directions and usually a bumpier ride for an investor.",
        formula="Daily volatility ≈ standard deviation of daily % changes",
        example_inputs={"window": 20},
        limitation="Volatility measures the size of moves, not their direction, and it changes over time.",
        check_question="One share typically moves about ±3.6% a day, another about ±1%. The first is…",
        check_options=["More volatile", "Less volatile", "Certain to rise"], check_answer_index=0,
        check_explanation="Larger typical moves mean higher volatility. It says nothing about direction.",
        source_url="https://zerodha.com/varsity/chapter/understanding-volatility-part-1/", reviewed_at="2026-12-08", applicability=["equity", "commodity", "ipo"],
    ),
    "drawdown": GlossaryEntry(
        term_id="drawdown", version=1, term="Drawdown",
        short_definition="The fall from a previous high to a later low, shown as a percentage.",
        why_it_matters="It shows how painful the worst stretch was for someone who bought at the high.",
        formula="Drawdown (%) = (Low − Previous high) ÷ Previous high × 100",
        example_inputs={"high": 300, "low": 240},
        limitation="Past drawdowns do not cap future ones. A new fall can be deeper.",
        check_question="A price falls from ₹300 to ₹240. What is the drawdown?",
        check_options=["−20%", "−25%", "−60%"], check_answer_index=0,
        check_explanation="(240 − 300) ÷ 300 = −0.20, a 20% drawdown.",
        source_url="https://zerodha.com/varsity/chapter/know-your-fund/", reviewed_at="2026-12-08", applicability=["equity", "commodity", "ipo"],
    ),
    "receivable_days": GlossaryEntry(
        term_id="receivable_days", version=1, term="Receivable (Debtor) Days",
        short_definition="Roughly how many days, on average, customers take to pay what they owe.",
        why_it_matters="When customers take longer to pay, profit can be booked while cash stays tied up, which may need borrowing.",
        formula="Debtor days ≈ Trade receivables ÷ Sales × 365",
        example_inputs={"previous": 76, "latest": 125},
        limitation="Year-end balances can be distorted by timing. Check the trend over several periods and the company's explanation.",
        check_question="Debtor days rise from 76 to 125. What does that suggest?",
        check_options=["Customers are taking longer to pay", "Sales doubled", "The company paid its suppliers faster"], check_answer_index=0,
        check_explanation="More debtor days means money owed by customers is taking longer to arrive.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratios-part-2/", reviewed_at="2026-12-08", applicability=["equity", "ipo"],
    ),
    "real_yield": GlossaryEntry(
        term_id="real_yield", version=1, term="Real Yield",
        short_definition="A bond's interest rate minus expected inflation: the return left after rising prices are taken into account.",
        why_it_matters="Gold pays no interest. When real yields rise, holding gold gives up more income, which can weigh on its price.",
        formula="Real yield ≈ Nominal yield − Expected inflation",
        example_inputs={"nominal_yield_pct": 6, "expected_inflation_pct": 4},
        limitation="The link between real yields and gold is strong at times and weak at others; currencies and demand also matter.",
        check_question="A bond yields 6% and expected inflation is 4%. What is the approximate real yield?",
        check_options=["2%", "10%", "4%"], check_answer_index=0,
        check_explanation="6% − 4% ≈ 2%.",
        source_url="https://www.cmegroup.com/education/lessons/product-gold", reviewed_at="2026-12-08", applicability=["commodity"],
    ),
    "promoter_holding": GlossaryEntry(
        term_id="promoter_holding",
        version=1,
        term="Promoter & Institutional Holding",
        short_definition="The percentage of a company's shares held by its founding promoters versus institutions (FIIs/DIIs) and retail public investors.",
        why_it_matters="High, stable promoter ownership signals insider alignment. Falling promoter stake paired with rising retail ownership can be a distribution warning.",
        formula="Total Ownership (100%) = Promoters % + FII % + DII % + Retail %",
        example_inputs={"promoters_pct": 68.5, "fii_pct": 4.2, "dii_pct": 6.8, "retail_pct": 20.5},
        limitation="Promoters sometimes dilute stake legitimately to fund growth or meet minimum public shareholding rules; check pledged shares too.",
        check_question="Which multi-quarter shareholding shift is typically a caution signal?",
        check_options=[
            "Promoters hold steady above 60% while DIIs add",
            "Promoter stake falls by 2+ pp while retail public stake rises by 2+ pp",
            "Promoters buy more shares in the open market",
        ],
        check_answer_index=1,
        check_explanation="Falling promoter ownership absorbed by retail investors can indicate insiders selling into retail demand.",
        source_url="https://zerodha.com/varsity/chapter/read-annual-report-company/",
        reviewed_at="2026-12-09",
        applicability=["equity"],
        calculator_kind=None,
    ),
    "price_divergence": GlossaryEntry(
        term_id="price_divergence",
        version=1,
        term="Business vs. Price Divergence",
        short_definition="Comparing a company's cumulative sales and profit growth separately against its share price change over matched 1Y, 3Y, 5Y, or 10Y endpoints.",
        why_it_matters="Shows whether the stock price has lagged behind operating growth or run far ahead of fundamentals—without collapsing growth and price into a single score.",
        formula="Compare Sales %, Profit %, and Stock Price % separately over matched periods",
        example_inputs={"sales_growth_pct": 10.0, "profit_growth_pct": 20.0, "price_change_pct": -20.0},
        limitation="A gap between business growth and share-price change does not guarantee a bargain—expensive starting valuation, rising debt, or weak cash flow can explain why a stock lagged.",
        check_question="If cumulative sales grew 10%, profit grew 20%, and the stock fell 20%, what should you check before assuming it is cheap?",
        check_options=[
            "Only add 10% + 20% to score mispricing",
            "Cash flow, debt, and starting valuation over the same period",
            "Ignore earnings and buy immediately",
        ],
        check_answer_index=1,
        check_explanation="Compare sales, profit, and price separately, and verify cash flow, debt, and starting valuation before treating any divergence as mispricing.",
        source_url="https://zerodha.com/varsity/chapter/equity-research-part-2/",
        reviewed_at="2026-12-09",
        applicability=["equity"],
        calculator_kind=None,
    ),
    "ofs": GlossaryEntry(
        term_id="ofs",
        version=1,
        term="Offer for Sale (OFS)",
        short_definition="Existing promoters or pre-IPO investors selling their shares to the public; proceeds go to selling shareholders rather than the company.",
        why_it_matters="Unlike a fresh issue, OFS capital does not expand plant, pay down company debt, or enter corporate cash reserves.",
        formula="OFS Share (%) = OFS Amount ÷ Total Issue Size × 100",
        example_inputs={"ofs_cr": 500, "total_issue_cr": 1500},
        limitation="A 100% OFS is not automatically bad if the business is already self-funded, nor is a fresh issue automatically good without productive uses.",
        check_question="When a company conducts a 100% Offer for Sale (OFS), where does the money raised go?",
        check_options=[
            "To the selling shareholders, leaving the company's cash balance unchanged",
            "Into the company's bank account for capital expenditure",
            "Half to employees and half to lenders",
        ],
        check_answer_index=0,
        check_explanation="OFS is a secondary share transfer from existing holders to IPO investors; the company receives zero fresh proceeds.",
        source_url="https://zerodha.com/varsity/chapter/the-ipo-markets-part-1/",
        reviewed_at="2026-12-15",
        applicability=["ipo"],
        calculator_kind=None,
    ),
    "waca": GlossaryEntry(
        term_id="waca",
        version=1,
        term="WACA (Weighted Average Cost of Acquisition)",
        short_definition="The average split- and bonus-adjusted price per share paid by promoters and early investors before the IPO.",
        why_it_matters="Comparing WACA to the IPO offer band shows how cheaply existing holders acquired shares they are now selling or holding.",
        formula="Offer ÷ WACA Multiple = IPO Offer Price ÷ Disclosed WACA (₹/share)",
        example_inputs={"offer_price": 400, "waca": 18.5},
        limitation="Early founders take multi-year risk well before IPO readiness, so low WACA alone does not prove overvaluation without comparing cash flows and peers.",
        check_question="An early investor's disclosed WACA is ₹25 per share and the IPO price is ₹250. What is the offer-to-WACA multiple?",
        check_options=["5x", "10x", "25x"],
        check_answer_index=1,
        check_explanation="₹250 ÷ ₹25 = 10x pre-IPO cost basis.",
        source_url="https://zerodha.com/varsity/chapter/the-ipo-markets-part-2/",
        reviewed_at="2026-12-15",
        applicability=["ipo"],
        calculator_kind=None,
    ),
    "anchor_lockin": GlossaryEntry(
        term_id="anchor_lockin",
        version=1,
        term="Anchor Book & Lock-in",
        short_definition="Institutional shares allotted one day before public bidding; in India, 50% unlock after 30 days and 50% after 90 days from allotment.",
        why_it_matters="Domestic mutual fund conviction supports the book, while the 30-day and 90-day unlock dates can trigger sudden secondary supply.",
        formula="Anchor Tranches = 50% unlocked at Day 30 + 50% unlocked at Day 90",
        example_inputs={"anchor_shares_cr": 3.38, "unlock_day_30_pct": 50, "unlock_day_90_pct": 50},
        limitation="Even marquee anchor participation reflects entry near institutional terms and does not guarantee secondary-market returns after lock-in expiry.",
        check_question="Under SEBI ICDR rules, when do mainboard IPO anchor investor shares unlock?",
        check_options=[
            "All shares trade freely on listing day",
            "50% after 30 days and 50% after 90 days from allotment",
            "100% locked in for 3 years",
        ],
        check_answer_index=1,
        check_explanation="Anchor investors face split lock-ins: half unlocks 30 days after allotment and the remaining half 90 days after allotment.",
        source_url="https://zerodha.com/varsity/chapter/the-ipo-process/",
        reviewed_at="2026-12-15",
        applicability=["ipo"],
        calculator_kind=None,
    ),
    "asba_allotment": GlossaryEntry(
        term_id="asba_allotment",
        version=1,
        term="ASBA & Allotment Odds",
        short_definition="Application Supported by Blocked Amount keeps bid money blocked in your bank account until allotment, where oversubscribed retail quotas allocate by lottery.",
        why_it_matters="Applying for multiple retail lots in one PAN does not raise allotment odds once retail subscription exceeds 1x—each unique PAN gets equal lottery weight for 1 lot.",
        formula="Implied Retail Odds ≈ 1 ÷ Retail Subscription Multiple (when > 1x)",
        example_inputs={"retail_times": 10.0},
        limitation="Actual odds also depend on valid applications vs. technical UPI/bank rejections, not just bid volume.",
        check_question="If the retail IPO category is subscribed 15x, how many lots should you bid under one PAN to maximize chances?",
        check_options=[
            "As many lots as possible under one PAN",
            "One minimum lot at cut-off price (additional lots under the same PAN give no edge in retail lottery)",
            "Bid below the floor price",
        ],
        check_answer_index=1,
        check_explanation="In oversubscribed Indian retail quotas, SEBI allotment distributes 1 lot per selected applicant by lottery regardless of extra lots in the same retail PAN.",
        source_url="https://zerodha.com/varsity/chapter/the-ipo-process/",
        reviewed_at="2026-12-15",
        applicability=["ipo"],
        calculator_kind=None,
    ),
    "ev_ebitda": GlossaryEntry(
        term_id="ev_ebitda",
        version=1,
        term="EV/EBITDA",
        short_definition="Enterprise Value divided by operating profit before depreciation and amortisation; values both equity and net debt together.",
        why_it_matters="Compare leveraged and debt-free IPO peers fairly without letting high interest expenses or non-operating tax effects disguise valuation.",
        formula="EV/EBITDA = (Market Cap + Debt − Cash) ÷ EBITDA",
        example_inputs={"ev_cr": 1200, "ebitda_cr": 150},
        limitation="Ignores capital-expenditure intensity and working-capital drag; unsuitable for banks and insurers.",
        check_question="Why check EV/EBITDA alongside P/E for a manufacturing IPO?",
        check_options=[
            "Because P/E ignores debt differences across companies",
            "Because EV/EBITDA excludes revenue",
            "Because EV/EBITDA replaces cash flow statements",
        ],
        check_answer_index=0,
        check_explanation="Enterprise value accounts for net debt, preventing heavily indebted companies from looking artificially cheap on P/E alone.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratios-part-3/",
        reviewed_at="2026-12-15",
        applicability=["equity", "ipo"],
        calculator_kind="ev_ebitda",
    ),
    "roce": GlossaryEntry(
        term_id="roce",
        version=1,
        term="ROCE (Return on Capital Employed)",
        short_definition="Pre-tax operating profit (EBIT) generated as a percentage of total equity plus debt employed in the business.",
        why_it_matters="Reveals capital efficiency before leverage effects; fresh IPO cash temporarily dilutes ROCE until deployed into productive assets.",
        formula="ROCE (%) = EBIT ÷ (Total Equity + Total Debt) × 100",
        example_inputs={"ebit_cr": 140, "capital_employed_cr": 1000},
        limitation="Not applicable to banks/NBFCs whose raw material is debt; check how unspent IPO cash lowers immediate post-issue ROCE.",
        check_question="A business earns ₹30 crore EBIT on ₹200 crore capital employed. What is its ROCE?",
        check_options=["6.7%", "15%", "30%"],
        check_answer_index=1,
        check_explanation="30 ÷ 200 × 100 = 15%.",
        source_url="https://zerodha.com/varsity/chapter/financial-ratios-part-1/",
        reviewed_at="2026-12-15",
        applicability=["equity", "ipo"],
        calculator_kind="roce",
    ),
    "free_float_mps": GlossaryEntry(
        term_id="free_float_mps",
        version=1,
        term="Free Float & MPS Overhang",
        short_definition="Shares available to trade publicly on listing; SEBI Minimum Public Shareholding (MPS) rules require listed companies to maintain at least 25% public float.",
        why_it_matters="Small initial float amplifies volatility and short-term spikes, while >75% post-IPO promoter ownership creates future forced stake sales to reach 25% public holding.",
        formula="Post-Issue Public Float (%) = 100% − Locked-in & Promoter Stake (%)",
        example_inputs={"promoter_post_pct": 82.0, "mps_min_public_pct": 25.0},
        limitation="Exemptions and timelines (typically up to 3 years) depend on SEBI rules and market-cap size at listing.",
        check_question="If promoters retain 82% ownership after an IPO, what overhang exists post-listing?",
        check_options=[
            "Forced secondary stake dilution to meet SEBI's 25% minimum public shareholding rule",
            "Automatic delisting within 30 days",
            "Double dividend payout requirement",
        ],
        check_answer_index=0,
        check_explanation="SEBI SCRR rules generally require at least 25% public shareholding within mandated timelines, meaning promoters above 75% face future supply overhang.",
        source_url="https://zerodha.com/varsity/chapter/the-ipo-markets-part-2/",
        reviewed_at="2026-12-15",
        applicability=["ipo"],
        calculator_kind=None,
    ),
}


def list_glossary_entries(asset_type: Optional[str] = None) -> list[GlossaryEntry]:
    entries = list(GLOSSARY_ENTRIES.values())
    if asset_type:
        entries = [e for e in entries if asset_type in e.applicability]
    return entries


def get_glossary_entry(term_id: str) -> Optional[GlossaryEntry]:
    return GLOSSARY_ENTRIES.get(term_id)


def evaluate_calculator(kind: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """Deterministic educational calculators for market terms."""
    if kind == "pe":
        price = float(inputs.get("price", 0))
        eps = float(inputs.get("eps", 0))
        if eps <= 0:
            return {"ok": False, "error": "P/E is not meaningful when EPS is zero or negative."}
        return {"ok": True, "result": round(price / eps, 2), "unit": "x", "note": f"₹{price:,.2f} / ₹{eps:,.2f} = {price / eps:.2f}x"}
    if kind == "pb":
        price = float(inputs.get("price", 0))
        bv = float(inputs.get("book_value_per_share", 0))
        if bv <= 0:
            return {"ok": False, "error": "P/B is not meaningful when book value per share is zero or negative."}
        return {"ok": True, "result": round(price / bv, 2), "unit": "x", "note": f"₹{price:,.2f} / ₹{bv:,.2f} = {price / bv:.2f}x"}
    if kind == "eps":
        profit = float(inputs.get("net_profit", 0))
        shares = float(inputs.get("shares", 0))
        if shares <= 0:
            return {"ok": False, "error": "Share count must be positive."}
        return {"ok": True, "result": round(profit / shares, 2), "unit": "₹ / share", "note": f"₹{profit:,.2f} / {shares:,.2f} = ₹{profit / shares:.2f}"}
    if kind == "face_value_dividend":
        fv = float(inputs.get("face_value", 10))
        pct = float(inputs.get("dividend_pct", 0))
        dps = fv * (pct / 100.0)
        return {"ok": True, "result": round(dps, 2), "unit": "₹ / share", "note": f"{pct:.1f}% of ₹{fv:.2f} face value = ₹{dps:.2f} per share"}
    if kind == "mcx_gold_lot":
        move_per_10g = float(inputs.get("move_per_10g", 100))
        lots = float(inputs.get("lots", 1))
        impact = move_per_10g * 100.0 * lots
        return {
            "ok": True,
            "result": round(impact, 2),
            "unit": "₹",
            "note": f"₹{move_per_10g:,.2f} per 10 g × 100 × {lots:g} lot(s) = ₹{impact:,.2f} before costs",
        }
    if kind == "operating_margin":
        op = float(inputs.get("operating_profit", 0))
        sales = float(inputs.get("sales", 0))
        if sales <= 0:
            return {"ok": False, "error": "Sales must be positive."}
        margin = op / sales * 100
        return {"ok": True, "result": round(margin, 2), "unit": "%", "note": f"₹{op:,.2f} ÷ ₹{sales:,.2f} × 100 = {margin:.1f}%"}
    if kind == "cagr":
        start = float(inputs.get("start", 0))
        end = float(inputs.get("end", 0))
        years = float(inputs.get("years", 0))
        if start <= 0 or end <= 0 or years <= 0:
            return {"ok": False, "error": "Start value, end value and years must all be positive."}
        growth = ((end / start) ** (1 / years) - 1) * 100
        return {"ok": True, "result": round(growth, 2), "unit": "% a year", "note": f"({end:,.2f} ÷ {start:,.2f})^(1/{years:g}) − 1 = {growth:.1f}% a year"}
    if kind == "ev_ebitda":
        ev = float(inputs.get("ev_cr", 0))
        ebitda = float(inputs.get("ebitda_cr", 0))
        if ebitda <= 0 or ev <= 0:
            return {"ok": False, "error": "Enterprise value and EBITDA must both be positive."}
        ratio = ev / ebitda
        return {"ok": True, "result": round(ratio, 2), "unit": "x", "note": f"₹{ev:,.2f} Cr ÷ ₹{ebitda:,.2f} Cr = {ratio:.2f}x"}
    if kind == "roce":
        ebit = float(inputs.get("ebit_cr", 0))
        cap = float(inputs.get("capital_employed_cr", 0))
        if cap <= 0:
            return {"ok": False, "error": "Capital employed must be positive."}
        val = ebit / cap * 100
        return {"ok": True, "result": round(val, 2), "unit": "%", "note": f"₹{ebit:,.2f} Cr ÷ ₹{cap:,.2f} Cr × 100 = {val:.1f}%"}
    return {"ok": False, "error": f"Unknown calculator kind: {kind}"}


def evaluate_concept_check(
    term_id: str,
    selected_index: int,
    prior_stage: int = 0,
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    entry = GLOSSARY_ENTRIES.get(term_id)
    if not entry:
        raise KeyError(f"Unknown term_id: {term_id}")
    now_dt = now or datetime.now(timezone.utc)
    correct = int(selected_index) == entry.check_answer_index
    intervals = DEFAULT_CONFIG.review_intervals_days
    if correct:
        stage = min(prior_stage + 1, len(intervals))
        days = intervals[stage - 1]
    else:
        stage = 0
        days = 0  # Earlier review opportunity
    next_review = (now_dt + timedelta(days=days)).isoformat()
    return {
        "term_id": term_id,
        "correct": correct,
        "explanation": entry.check_explanation,
        "review_stage": stage,
        "next_review_at": next_review,
        "next_review_days": days,
    }


def pick_daily_concept(
    asset_type: str,
    progress_by_term: dict[str, LearningProgress],
) -> Optional[GlossaryEntry]:
    """Offer one relevant daily concept based on asset type and saved/due terms."""
    candidates = list_glossary_entries(asset_type=asset_type)
    if not candidates:
        return None
    # Prefer terms not yet answered correctly
    for entry in candidates:
        prog = progress_by_term.get(entry.term_id)
        if prog is None or not prog.answered_correctly:
            return entry
    return candidates[0]
