# Product and launch notes

## Initial users
Senior citizens, students, first-time digital payment users, rural smartphone users and small merchants who may receive unexpected payment requests, KYC messages, OTP requests or remote-access instructions.

## First use case
A person receives a call or message that asks them to share an OTP, disclose a UPI PIN, install a remote-access app or approve an unexpected payment. They describe the situation to VOIZ and receive a plain-language explanation.

## Initial reach plan
Pilot through local digital-literacy groups, college communities, small-business associations and community organisations. Begin with a small opt-in pilot and measure comprehension, usefulness and false alarms before claiming scale.

## Success metrics
- Completion rate for the core voice-to-guidance flow.
- Percentage of users who can correctly identify the warning sign after the interaction.
- User-reported clarity and confidence.
- Detection precision/recall on a consented, reviewed test set.
- Speech recognition completion by language and device.
- Accessibility and task completion for older users.

Do not claim a user count, accuracy percentage or fraud reduction until measured.

## Dependencies and fallback
- Browser Web Speech API: free to use in supported browsers but availability and processing are browser/vendor dependent. Typed input is the fallback.
- Speech Synthesis API: device/browser voices vary. On-screen response remains available.
- Local rule engine: no third-party model or API key needed for the prototype.
- Future LLM/ASR integration: must be optional, cost-capped, privacy-reviewed and replaceable. If provider is unavailable or key is missing, retain the local rules and clearly label the result as heuristic.

## Main risks
False negatives, false positives, dialect and transcription errors, overreliance, evolving scam language, privacy leakage and third-party speech service availability. Mitigate through cautious wording, no “safe” guarantee, transcription review, typed fallback, minimal data collection, test-set evaluation and official-channel verification advice.

## Go-to-market hypothesis
Start with community demos and partnerships with colleges, local digital-literacy programmes and small-business groups. Use multilingual short videos and workshops to drive adoption. Validate repeat usage and comprehension before paid distribution.

## Market context source notes

- Government of India (Ministry of Finance) reported 55.49 crore users onboarded on UPI as of June 2026: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2286608
- Government of India reported UPI serving more than 55.49 crore individuals and 6.5 crore merchants: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2298492
- These figures describe the wider UPI ecosystem, not active VOIZ users or a direct revenue forecast.
