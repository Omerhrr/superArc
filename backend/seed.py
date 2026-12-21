"""Seed SuperArc with realistic Arc-ecosystem demo data."""
import random
from datetime import timedelta

from core.db import Base, engine, SessionLocal
from core.utils import utcnow
from core.security import hash_password
from modules.accounts.models import User
from modules.listings.models import Listing, Activity
from modules.submissions.models import Submission
from modules.escrow.models import EscrowTx
from modules.escrow.chain import ESCROW_ADDRESS

random.seed(42)

# ---------------------------------------------------------------- users
sponsors = [
    ("circle@arc.dev", "circle", "Circle", "Circle issues USDC and builds the infrastructure for money to move at the speed of the internet.", "Circle", "0xc1rc1e0000000000000000000000000000000001", ["Payments", "Stablecoins"]),
    ("arc-labs@arc.dev", "arclabs", "Arc Labs", "Core contributor team building developer tooling for the Arc network.", "Arc Labs", "0xarclabs000000000000000000000000000000001", ["Infrastructure", "Developer Tools"]),
    ("nexus-pay@arc.dev", "nexuspay", "NexusPay", "Borderless payroll for remote teams, built on Arc with USDC settlement.", "NexusPay", "0xnexuspay00000000000000000000000000000001", ["Fintech", "Payroll"]),
    ("meshfi@arc.dev", "meshfi", "MeshFi", "DeFi liquidity layer bringing real-world yield on-chain via Arc.", "MeshFi", "0xmeshfi0000000000000000000000000000000001", ["DeFi", "Liquidity"]),
    ("fx-engine@arc.dev", "arcfx", "Arc FX Desk", "Built-in FX engine examples and institutional stablecoin FX tooling.", "Arc FX", "0xarcfx00000000000000000000000000000000001", ["FX", "Institutional"]),
]

members = [
    ("maya@builder.dev", "mayacodes", "Maya Okafor", "Full-stack dev shipping EVM tooling since the parachain days. Design-minded engineer.", ["Solidity", "React", "TypeScript"], 160),
    ("leo@design.io", "leodesigns", "Leo Marchetti", "Product designer obsessed with clean fintech UX and motion design.", ["Figma", "UI/UX", "Motion"], 40),
    ("ana@content.dev", "anawrites", "Ana Petrova", "Crypto content strategist. Ex-journalist, now writing for protocols.", ["Writing", "SEO", "Research"], 300),
    ("kofi@build.dev", "kofibuilds", "Kofi Mensah", "Smart contract auditor. Found 12+ criticals across L2s.", ["Solidity", "Auditing", "Foundry"], 90),
    ("rin@tokyo.dev", "rinbuilds", "Rin Tanaka", "Frontend engineer & data-viz nerd. Loves dashboards.", ["Vue", "D3.js", "Data Viz"], 200),
    ("sofia@latam.dev", "sofiacodes", "Sofia Ramirez", "Backend engineer focused on payments infrastructure.", ["Python", "FastAPI", "Postgres"], 280),
    ("dev@memefactory", "memedev", "Jide Adeyemi", "Growth marketer and meme architect for DeFi protocols.", ["Marketing", "Memes", "Community"], 340),
    ("hanna@viz.dev", "hannaviz", "Hanna Schmidt", "Brand designer for early-stage fintech startups.", ["Branding", "Illustration"], 120),
    ("arjun@india.dev", "arjuncodes", "Arjun Patel", "Full-stack + AI integrations. Builds autonomous agents.", ["Python", "LangChain", "Next.js"], 20),
    ("emma@london.dev", "emmabuilds", "Emma Clarke", "Technical writer. I turn complex protocol docs into clear guides.", ["Docs", "Technical Writing"], 260),
]

# ---------------------------------------------------------------- listings
bounties = [
    ("Build a USDC Paymaster Dashboard for Arc", "Design and build a small Next.js dashboard that shows sponsored gas spend for a set of Arc accounts.\n\nRequirements:\n- Connect to an Arc RPC endpoint and read paymaster balances\n- Chart daily gas spend per account (USDC-denominated)\n- Clean dark UI, mobile responsive\n- Deliver a public GitHub repo + 2-min Loom walkthrough\n\nJudging criteria: correctness (40%), design (30%), code quality (20%), video (10%).", 2000, "Development", ["React", "Solidity", "RPC"], 21, True),
    ("Design the SuperArc Mobile App Splash Screens", "We need 3 splash screens + 1 empty-state design for the upcoming SuperArc mobile companion app.\n\nRequirements:\n- Match the dark fintech aesthetic (near-black background, lime accent)\n- Include light-mode variants\n- Deliver Figma file with auto-layout\n\nBonus: subtle animation specs.", 500, "Design", ["Figma", "UI/UX", "Mobile"], 12, True),
    ("A Deep Dive into Stablecoin Payroll for Remote Teams", "Write a 1,500-2,000 word article exploring how remote-first companies can run payroll in USDC on Arc.\n\nRequirements:\n- Interview at least one team already doing crypto payroll\n- Cover compliance basics, FX considerations and tax handling\n- Publish on your own blog or X thread (min 12 posts)\n\nOriginal research scores highest.", 800, "Content", ["Writing", "Research"], 18, False),
    ("Arc Escrow Contract Security Review Challenge", "Review the reference SuperArc escrow Solidity contract (provided after sign-up) and submit a written audit report.\n\nRequirements:\n- Identify at least 3 real issues with severity ratings\n- Include PoCs where possible (Foundry tests)\n- No AI-generated boilerplate - we check.\n\nTop submission wins; runner-up may receive a partial prize if findings warrant it.", 3000, "Development", ["Solidity", "Auditing", "Foundry"], 24, False),
    ("Meme Contest: USDC as Gas, Explained in One Image", "Create the single best meme/explainer image that communicates why paying gas in USDC (instead of a volatile token) matters for mainstream users.\n\nRules:\n- One image per submission\n- Original artwork only\n- We will repost winners on the official account\n\nJudged on clarity + humor.", 250, "Other", ["Memes", "Marketing"], 10, False),
    ("Build a Stablecoin FX Rate Widget", "Build a small embeddable web widget that shows live FX conversion rates using Arc's built-in FX engine data (simulated feed provided).\n\nRequirements:\n- Pure HTML/JS/CSS, no framework\n- Under 15KB gzipped\n- Theming support via CSS variables\n\nDeliver npm package or CDN snippet.", 750, "Development", ["JavaScript", "CSS"], 15, False),
    ("Redesign the SuperArc Leaderboard Page", "Our leaderboard works but it's boring. Make it delightful.\n\nRequirements:\n- Figma redesign, dark theme\n- Show rank, earnings, win streaks, badges\n- Prototype with hover states\n\nPrior experience with data-heavy dashboards preferred.", 600, "Design", ["Figma", "Data Viz"], 14, False),
    ("Write Developer Docs: Getting Started on Arc Testnet", "Create a 'Getting Started on Arc' guide covering wallet setup, obtaining testnet USDC, and deploying a first contract.\n\nRequirements:\n- Markdown, submit as PR to our docs repo\n- Include code snippets and screenshots\n- Audience: web2 devs new to crypto\n\nWe may commission more docs from the winner.", 400, "Content", ["Docs", "Technical Writing"], 16, False),
    ("Build an Autonomous Treasury Agent on Arc", "Prototype an agent that monitors a treasury wallet and auto-diversifies between USDC and yield positions per policy rules.\n\nRequirements:\n- Python or TypeScript\n- Runs against Arc testnet (simulated)\n- Explainable decisions log\n\nJudged on safety-first design.", 1500, "Development", ["Python", "Agent", "Solidity"], 30, True),
    ("Token-Gated Community Portal Concept", "Concept designs for a token-gated community portal where holders of an Arc-native membership NFT access private channels.\n\nDeliverables:\n- 5 key screens in Figma\n- Landing page concept\n- Notation of gating logic per screen", 450, "Design", ["Figma", "UI/UX"], 12, False),
]

projects = [
    ("Senior Solidity Engineer - Arc Escrow Library (Contract)", "Arc Labs is commissioning an experienced Solidity engineer to extend our open escrow library with multi-token support and dispute resolution flows.\n\nEngagement:\n- 6-week contract, remote\n- Weekly syncs with core team\n- Deliverable: audited-ready contracts + test suite\n\nWe are looking for proven EVM contract work - include your GitHub.", 12000, "Development", ["Solidity", "Foundry"], 30, True),
    ("Brand Identity for NexusPay (Project)", "NexusPay needs a full brand identity refresh: logo system, typography, color tokens, pitch deck template and social kit.\n\nEngagement:\n- 4-week engagement\n- Close collaboration with founders\n- Deliverable: complete Figma brand library\n\nInclude 2-3 relevant brand projects in your submission.", 8000, "Design", ["Branding", "Figma"], 21, False),
    ("Technical Content Lead - Stablecoin Finance Series (Contract)", "Own a 12-part content series on stablecoin finance on Arc: payments, FX, compliance, agent commerce.\n\nEngagement:\n- 3-month contract\n- 2 pieces per month, we provide research support\n- Publishes under your byline with protocol distribution\n\nShow writing samples.", 6000, "Content", ["Writing", "Research"], 30, False),
    ("Frontend Engineer - SuperArc Explorer Widgets (Contract)", "Build a set of embeddable widgets (tx feed, escrow status, leaderboard) for third-party Arc apps.\n\nEngagement:\n- 8-week contract\n- Vue 3 + TypeScript, web components\n- Deliverable: published npm package + docs site", 9500, "Development", ["Vue", "TypeScript"], 21, False),
    ("Growth Marketer - USDC Onramp Campaign (Contract)", "Run a 6-week growth campaign driving developers to try Arc's testnet faucet and deploy their first contract.\n\nEngagement:\n- Owned: X, dev forums, Discord events\n- Weekly metrics reporting\n- Bonus tied to active wallet growth", 7000, "Other", ["Marketing", "Community"], 21, False),
]

grants = [
    ("Arc Developer Grants - Stablecoin Infrastructure", "Rolling grants for open-source tooling that improves stablecoin infrastructure on Arc: SDKs, indexers, bridges, wallets.\n\nTypical award: 2,000-10,000 USDC per milestone.\n\nApply with a 1-page spec, milestone plan and team background.", 10000, "Development", ["Infrastructure", "Open Source"], 45, True),
    ("Arc Creator Fund - Community Content", "Grants for creators producing high-quality educational content about Arc and USDC: video courses, newsletters, tutorials in any language.\n\nTypical award: 500-2,000 USDC per content milestone.\n\nSubmit your content plan and 2 samples.", 2000, "Content", ["Video", "Writing"], 30, False),
    ("Arc Design Grants - Open Source UI Kits", "Funding for open-source UI kits and design systems purpose-built for fintech apps on Arc.\n\nTypical award: 1,000-3,000 USDC.\n\nSubmit your design system proposal with component list.", 3000, "Design", ["UI Kits", "Figma"], 30, False),
]

subs_seed = [
    # (listing_idx, member_idx, link, content)
    (0, 0, "https://github.com/mayacodes/arc-paymaster-dash", "Built the full dashboard with live RPC reads and Recharts visualizations. Loom in repo README."),
    (0, 4, "https://github.com/rinbuilds/fx-gas-widget", "Vue-based widget adapted for the dashboard brief - includes account switching and CSV export."),
    (0, 5, "https://github.com/sofiacodes/paymaster-explorer", "FastAPI backend + React frontend, cached RPC layer for speed."),
    (1, 1, "https://figma.com/file/superarc-splash", "Three dark splash concepts plus empty states, animation specs included in page 4."),
    (1, 7, "https://figma.com/file/arc-splash-v2", "Bold typographic direction with lime gradient accents, light mode variants attached."),
    (2, 2, "https://anawrites.substack.com/stablecoin-payroll", "Interviewed 2 teams running USDC payroll. Includes FX and compliance sections."),
    (2, 9, "https://emmabuilds.dev/payroll-deep-dive", "12-part X thread version plus long-form blog, original data survey of 40 remote teams."),
    (3, 3, "https://github.com/kofibuilds/escrow-audit", "Found 4 issues: 1 critical reentrancy vector on claim, 1 medium rounding, 2 low."),
    (4, 6, "https://x.com/memedev/status/gas-usdc", "Two-panel meme: 'gas price when your token pumps vs USDC' - clarity tested on 5 normies."),
    (4, 7, "https://x.com/hannaviz/status/stable-gas", "Illustrated explainer in the style of a subway map."),
    (5, 4, "https://rinbuilds.dev/fx-widget", "9.2KB gzipped, CSS-var theming, demo page included."),
    (6, 1, "https://figma.com/file/leaderboard-redesign", "Rank cards with streak flames and confetti micro-interaction on hover."),
    (7, 9, "https://github.com/emmabuilds/arc-docs/pull/12", "PR with full getting-started guide, 14 screenshots, tested on fresh MetaMask."),
    (7, 2, "https://anawrites.dev/arc-getting-started", "Guide with FAQ section addressing common web2 dev questions."),
    (8, 8, "https://github.com/arjuncodes/treasury-agent", "Policy-driven agent with decision log, killed-process safety rails, testnet sim."),
    (8, 5, "https://github.com/sofiacodes/treasury-agent-py", "FastAPI service wrapper around the agent core, includes alerting webhook."),
    (9, 7, "https://figma.com/file/token-portal", "5 screens + landing concept, gating logic annotated."),
]

project_subs = [
    (10, 3, "https://github.com/kofibuilds", "Shipped 3 production EVM libraries. Excited by the dispute-resolution spec."),
    (11, 7, "https://hannaviz.dev/brand", "Led brand for 2 fintech seed rounds. Portfolio attached."),
    (12, 2, "https://anawrites.substack.com", "12-part outline attached, published 200+ pieces under byline."),
    (13, 4, "https://github.com/rinbuilds/widgets", "Built similar web-component widget kits at a payments startup."),
    (14, 6, "https://memefactory.dev/case-study", "Ran a faucet campaign that grew 4.2k active wallets in 6 weeks."),
]

winners_seed = {
    0: [0],   # listing 0 -> member 0 (mayacodes)
    1: [1],   # splash design -> leo
    2: [2],   # payroll article -> ana
    4: [6],   # meme contest -> memedev
    5: [4],   # fx widget -> rin
    6: [1],   # leaderboard redesign -> leo
}

completed_bounty_idx = [0, 1, 2, 4, 5, 6]


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(User).count() > 0:
        print("Seed skipped: database already populated")
        return

    users = []
    for email, username, name, bio, org, wallet, skills in sponsors:
        u = User(email=email, password_hash=hash_password("password123"), username=username,
                 display_name=name, bio=bio, role="sponsor", org_name=org, wallet_address=wallet,
                 skills=skills, avatar_hue=random.randint(0, 360))
        users.append(u)
        db.add(u)
    for email, username, name, bio, skills, hue in members:
        u = User(email=email, password_hash=hash_password("password123"), username=username,
                 display_name=name, bio=bio, role="member", skills=skills, avatar_hue=hue,
                 wallet_address=f"0x{username[:8].ljust(8, '0')}{random.randint(10**11, 10**12):012x}"[:42],
                 x_username=username)
        users.append(u)
        db.add(u)
    db.flush()

    listings = []
    now = utcnow()
    for i, (title, desc, reward, cat, skills, dl, feat) in enumerate(bounties):
        sponsor = users[i % len(sponsors)]
        l = Listing(type="bounty", title=title, description=desc, sponsor_id=sponsor.id,
                    reward_usdc=reward, winner_count=1, category=cat, skills=skills,
                    deadline=now + timedelta(days=dl), is_featured=feat,
                    status="open", created_at=now - timedelta(days=random.randint(1, 10)))
        listings.append(l)
        db.add(l)
    for i, (title, desc, reward, cat, skills, dl, feat) in enumerate(projects):
        sponsor = users[(i + 2) % len(sponsors)]
        l = Listing(type="project", title=title, description=desc, sponsor_id=sponsor.id,
                    reward_usdc=reward, winner_count=1, category=cat, skills=skills,
                    deadline=now + timedelta(days=dl), is_featured=feat,
                    status="open", created_at=now - timedelta(days=random.randint(5, 20)))
        listings.append(l)
        db.add(l)
    for i, (title, desc, reward, cat, skills, dl, feat) in enumerate(grants):
        sponsor = users[i % 2]
        l = Listing(type="grant", title=title, description=desc, sponsor_id=sponsor.id,
                    reward_usdc=reward, winner_count=1, category=cat, skills=skills,
                    deadline=now + timedelta(days=dl), is_featured=feat,
                    status="open", created_at=now - timedelta(days=random.randint(2, 15)))
        listings.append(l)
        db.add(l)
    db.flush()

    # escrow: fund everything
    for l in listings:
        tx = EscrowTx(listing_id=l.id, kind="fund", amount_usdc=l.reward_usdc,
                      tx_hash="0x" + random.randbytes(32).hex(),
                      from_address=l.sponsor.wallet_address or "0xsponsor", to_address=ESCROW_ADDRESS,
                      created_at=l.created_at)
        l.escrow_status = "funded"
        db.add(tx)
        db.add(Activity(kind="new_listing", listing_id=l.id,
                        message=f"New {l.type} '{l.title[:60]}' live with {l.reward_usdc:,} USDC funded on Arc",
                        user_id=l.sponsor_id, created_at=l.created_at))

    # submissions
    all_subs = subs_seed + project_subs
    created = {}
    for lidx, midx, link, content in all_subs:
        l = listings[lidx]
        m = users[len(sponsors) + midx]
        if l.status == "completed" and lidx in winners_seed and m.id not in [users[len(sponsors) + w].id for w in winners_seed.get(lidx, [])]:
            continue
        s = Submission(listing_id=l.id, user_id=m.id, link=link, content=content,
                       submitted_at=now - timedelta(days=random.randint(0, 5)))
        db.add(s)
        created[(lidx, midx)] = s
        db.add(Activity(kind="submission", listing_id=l.id, user_id=m.id,
                        message=f"@{m.username} submitted to '{l.title[:60]}'",
                        created_at=s.submitted_at))
    db.flush()

    # winners
    for lidx, winner_members in winners_seed.items():
        l = listings[lidx]
        for rank, midx in enumerate(winner_members, start=1):
            s = created.get((lidx, midx))
            if not s:
                continue
            s.status = "accepted"
            s.placement = rank
            share = l.reward_usdc // max(1, l.winner_count)
            tx = EscrowTx(listing_id=l.id, kind="release", amount_usdc=share,
                          tx_hash="0x" + random.randbytes(32).hex(),
                          from_address=ESCROW_ADDRESS, to_address=s.user.wallet_address or "0xsolver",
                          created_at=now - timedelta(days=random.randint(0, 3)))
            db.add(tx)
            db.add(Activity(kind="winner", listing_id=l.id, user_id=s.user_id,
                            message=f"@{s.user.username} won {rank}{'st' if rank == 1 else 'nd'} place in '{l.title[:50]}' ({share:,} USDC)",
                            created_at=tx.created_at))
        l.status = "completed"
        l.escrow_status = "released"

    db.commit()
    print(f"Seeded: {db.query(User).count()} users, {db.query(Listing).count()} listings, {db.query(Submission).count()} submissions")


if __name__ == "__main__":
    run()
