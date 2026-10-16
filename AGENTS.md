# Induktr Studio Workspace Guidelines

**Lead Architect & Founder:** Nikita Voitenko  
**Mission:** High-Performance Autonomous Systems, Enterprise Web3/AI Architectures & Ultra-Fast Reactive UIs.

## 1. Engineering Principles
- **No Fragile Code / No Lazy Placeholders:** Every implementation must be complete, working, and type-safe. Never leave `// TODO: implement logic` or unhandled exceptions.
- **Optimistic UI & Zero-Latency UX:** For high-frequency actions and blockchain integrations (SVM/Solana), always utilize optimistic client state coupled with asynchronous RPC confirmation.
- **Design Standard:** Dark mode by default, 60 FPS animations, clean typographic hierarchy, responsive layout (mobile, tablet, desktop).

## 2. Methodology
- All major architecture audits, feature deconstructions, and client negotiation pitches must align with the **TSD Socratic Dialogue Protocol (v27.2.2)** located in `.agents/skills/tsd-protocol/SKILL.md`.

## 3. Web3 & SVM Rules
- RPC connections must implement retry handling and graceful fallbacks.
- Never block UI synchronously on blockchain finalization.
